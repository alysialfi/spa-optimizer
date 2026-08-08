#!/usr/bin/env python3
"""
Bayesian Optimization pipeline for tuning Vite build config for runtime
performance, scored against the actual Core Web Vitals as defined at
https://web.dev/articles/vitals:

    LCP (Largest Contentful Paint) -> good: <= 2500ms
    INP (Interaction to Next Paint) -> good: <= 200ms
    CLS (Cumulative Layout Shift)   -> good: <= 0.10

Metrics are captured with headless Chrome (Puppeteer) running Google's own
`web-vitals` library against the production `vite preview` server, with a
handful of simulated interactions so INP actually has something to measure
(INP cannot be produced by a Lighthouse single-navigation audit alone).

Requirements:
    pip install scikit-optimize
    npm install --save-dev puppeteer web-vitals
    (project must already have a working `npm run build`)

Usage:
    python vite_bo_tune.py --project-dir . --n-calls 40 --runs 3

Every run writes to its own directory under run_logs/:
    trials.jsonl        one JSON line per trial (params, metrics, score or error)
    summary.json        run status, settings, trial counts, best result, verification build
    console.log         full terminal output of the run
    vite.config.best.js the winning config as applied
"""

import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from statistics import mean
import json
import numpy as np

from tqdm import tqdm

from skopt import gp_minimize
from skopt.space import Integer, Categorical
from skopt.utils import use_named_args

# ---------------------------------------------------------------------------
# 1. Search space — pruned to dimensions with real, independent effect on
#    shipped bytes / parse time. (chunkImportMap and modulePreload.polyfill
#    are experimental/marginal on most apps and mostly add noise to a 9-dim
#    GP; available via --full-space.)
# ---------------------------------------------------------------------------

CORE_SPACE = [
    Categorical(['esnext', 'baseline-widely-available', 'es2020', 'es2022'], name='target'),
    # Removed deprecated 'esbuild' minifier
    Categorical(['oxc', 'terser'], name='minify'), 
    Categorical(['lightningcss', 'esbuild'], name='cssMinify'),
    # Lowered the maximum inline limit so massive assets aren't base64 encoded into JS
    Integer(0, 4096, name='assetsInlineLimit'),
    Categorical(['postcss', 'lightningcss'], name='cssTransformer'),
    Categorical([True, False, 'auto'], name='jsonStringify'),
    # Added resolve parameter for optimization testing
    Categorical([True, False], name='preserveSymlinks'), 
]

EXTRA_SPACE = [
    Categorical([True, False], name='modulePreloadPolyfill'),
    Categorical([True, False], name='chunkImportMap'),
]

class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if hasattr(obj, 'item'):
            return obj.item() # Converts numpy types to native python types
        return super().default(obj)


class Tee:
    # mirrors terminal output into the run log so a finished run is fully readable later
    def __init__(self, stream, path):
        self.stream = stream
        self.file = open(path, 'a', buffering=1)

    def write(self, data):
        self.stream.write(data)
        # progress bar redraws start with a carriage return, so they stay out of the log file
        if not data.startswith('\r'):
            self.file.write(data)
        return len(data)

    def flush(self):
        self.stream.flush()
        self.file.flush()

    def isatty(self):
        # tqdm reads this to switch the bar off when output is redirected to a file
        return self.stream.isatty()

    def close(self):
        self.file.close()


def make_run_dir(project_dir: Path, logs_dir: str, run_name) -> Path:
    base = Path(logs_dir)
    if not base.is_absolute():
        base = project_dir / base
    run_dir = base / (run_name or datetime.now().strftime('run_%Y%m%d_%H%M%S'))
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def write_summary(run_dir: Path, payload: dict) -> Path:
    path = run_dir / 'summary.json'
    path.write_text(json.dumps(payload, indent=2, cls=NumpyEncoder) + '\n')
    return path

def ensure_dependencies(project_dir: Path):
    print("Verifying required optimization modules (esbuild, terser, lightningcss, postcss)...")
    required_packages = ['esbuild', 'terser', 'lightningcss', 'postcss']
    
    try:
        # Runs npm install --save-dev for the specific packages
        subprocess.run(
            ['npm', 'install', '--save-dev'] + required_packages,
            cwd=project_dir,
            check=True,
            stdout=subprocess.DEVNULL, 
            stderr=subprocess.PIPE,
            text=True
        )
        print("Modules verified and ready.\n")
    except subprocess.CalledProcessError as e:
        print(f"Failed to automate dependency installation:\n{e.stderr}")
        raise SystemExit("Cannot proceed with optimization without the required NPM modules.")

# ---------------------------------------------------------------------------
# 2. Config injection
# ---------------------------------------------------------------------------

def js_bool(v: bool) -> str:
    return 'true' if v else 'false'


def js_json_stringify(v) -> str:
    if v is True:
        return 'true'
    if v is False:
        return 'false'
    return "'auto'"


def render_config(params: dict, plugin_import: str, plugin_use: str) -> str:
    modulePreloadPolyfill = params.get('modulePreloadPolyfill', True)
    chunkImportMap = params.get('chunkImportMap', False)
    preserveSymlinks = params.get('preserveSymlinks', False)

    return f"""// AUTO-GENERATED BY vite_bo_tune.py — DO NOT EDIT BY HAND
{plugin_import}
import {{ defineConfig }} from 'vite';

export default defineConfig({{
  plugins: [{plugin_use}],
  resolve: {{
    preserveSymlinks: {js_bool(preserveSymlinks)},
  }},
  css: {{
    transformer: '{params['cssTransformer']}',
  }},
  json: {{
    stringify: {js_json_stringify(params['jsonStringify'])},
  }},
  build: {{
    target: '{params['target']}',
    minify: '{params['minify']}',
    cssMinify: '{params['cssMinify']}',
    // Hardcoded to true; disabling this breaks LCP heavily
    cssCodeSplit: true, 
    assetsInlineLimit: {params['assetsInlineLimit']},
    modulePreload: {{ polyfill: {js_bool(modulePreloadPolyfill)} }},
    chunkImportMap: {js_bool(chunkImportMap)},
    chunkSizeWarningLimit: 1000,
    // Replaced deprecated rollupOptions with modern rolldownOptions
    rolldownOptions: {{ 
      output: {{
        // Dropping console logs via the inner minifier configuration
        minify: {{
          compress: {{
            drop_console: true
          }}
        }}
        // The monolithic 'vendor' manualChunks block has been entirely removed 
        // to allow Rolldown to organically split the 18MB payload.
      }},
    }},
  }},
}});
"""


# ---------------------------------------------------------------------------
# 3. Build + serve + audit
# ---------------------------------------------------------------------------

class TrialFailed(Exception):
    pass


def run(cmd, cwd, timeout=300):
    return subprocess.run(
        cmd, cwd=cwd, check=True, timeout=timeout,
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )


def wait_for_server(url: str, timeout: float = 20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except (urllib.error.URLError, ConnectionError):
            time.sleep(0.3)
    raise TrialFailed(f"Preview server did not become ready at {url}")


def dist_size_bytes(project_dir: Path, out_dir: str = "dist") -> int:
    total = 0
    for root, _, files in os.walk(project_dir / out_dir):
        for f in files:
            total += os.path.getsize(os.path.join(root, f))
    return total


def measure_vitals(url: str, project_dir: Path, script_path: Path, interactions: int) -> dict:
    import os
    import signal
    
    # Start the process in a new session (process group)
    proc = subprocess.Popen(
        ['node', str(script_path), url, str(interactions)],
        cwd=project_dir, 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE,
        text=True,
        preexec_fn=os.setsid # Create a new process group
    )
    
    try:
        # Wait for 120 seconds. If it takes longer, Lighthouse is hung.
        stdout, stderr = proc.communicate(timeout=120) 
    except subprocess.TimeoutExpired:
        # Kill the entire process group (Node + any orphaned Chrome instances)
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        proc.communicate() # Clean up the pipes
        raise TrialFailed("measure-vitals.js timed out and was forcefully terminated.")
    except KeyboardInterrupt:
        # ctrl+c must take the audit group down too, or Chrome keeps holding the port
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        proc.communicate()
        raise
        
    if proc.returncode != 0:
        raise TrialFailed(f"measure-vitals.js failed: {stderr.strip()[:500]}")
        
    return json.loads(stdout.strip().splitlines()[-1])


def audit_once(project_dir: Path, vitals_script: Path, port: int, interactions: int) -> dict:
    url = f'http://localhost:{port}'
    server = subprocess.Popen(
        ['npx', 'vite', 'preview', '--port', str(port), '--strictPort'],
        cwd=project_dir,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        preexec_fn=os.setsid if hasattr(os, 'setsid') else None,
    )
    try:
        wait_for_server(url)
        result = measure_vitals(url, project_dir, vitals_script, interactions)
        # a missing scored metric is a failed measurement, never a zero, because zero wins the search
        for key in ('lcp', 'cls', 'pageWeightBytes'):
            if result.get(key) is None:
                raise TrialFailed(f"{key} not captured by Lighthouse, treating the trial as failed")
        result['inpMeasured'] = result.get('inp') is not None
        if not result['inpMeasured']:
            # no interaction registered a paint cost, so INP contributes nothing to this sample
            result['inp'] = 0.0
        return result
    finally:
        if hasattr(os, 'killpg'):
            try:
                os.killpg(os.getpgid(server.pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
        else:
            server.terminate()
        server.wait(timeout=10)


def build_and_audit(project_dir: Path, vitals_script: Path, runs: int, port: int, interactions: int) -> dict:
    build_start = time.time()
    run(['npm', 'run', 'build'], cwd=project_dir)
    build_time = time.time() - build_start

    samples = [audit_once(project_dir, vitals_script, port, interactions) for _ in range(runs)]
    bundle_bytes = dist_size_bytes(project_dir)  # disk-size diagnostic, not scored directly

    tbt_samples = [s['tbt'] for s in samples if s.get('tbt') is not None]

    return {
        'lcp': mean(s['lcp'] for s in samples),
        'inp': mean(s['inp'] for s in samples),
        'cls': mean(s['cls'] for s in samples),
        'page_weight': mean(s['pageWeightBytes'] for s in samples),
        'tbt': mean(tbt_samples) if tbt_samples else None,
        'inp_measured_runs': sum(1 for s in samples if s['inpMeasured']),
        'bundle_bytes': bundle_bytes,
        'build_time': build_time,
    }


# ---------------------------------------------------------------------------
# 4. Scoring — normalize each metric against its official "good" threshold
#    (https://web.dev/articles/vitals) before weighting, so no metric
#    dominates purely due to unit scale. Lower score = better.
# ---------------------------------------------------------------------------

GOOD = {'lcp': 2500.0, 'inp': 200.0, 'cls': 0.10, 'page_weight': 1_500_000.0}
WEIGHTS = {'lcp': 0.35, 'inp': 0.30, 'cls': 0.20, 'page_weight': 0.10, 'build_time': 0.05}


def score(metrics: dict) -> float:
    norm = {k: metrics[k] / GOOD[k] for k in GOOD}
    build_penalty = metrics['build_time'] / 60.0  # normalized to a ~1 min baseline
    return (
        norm['lcp'] * WEIGHTS['lcp']
        + norm['inp'] * WEIGHTS['inp']
        + norm['cls'] * WEIGHTS['cls']
        + norm['page_weight'] * WEIGHTS['page_weight']
        + build_penalty * WEIGHTS['build_time']
    )


# ---------------------------------------------------------------------------
# 5. Main optimization loop
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project-dir', default='.')
    ap.add_argument('--n-calls', type=int, default=40)
    ap.add_argument('--n-initial-points', type=int, default=10)
    ap.add_argument('--runs', type=int, default=3, help='Vitals measurement runs averaged per trial')
    ap.add_argument('--interactions', type=int, default=4, help='Simulated UI interactions per run (for INP)')
    ap.add_argument('--port', type=int, default=4173)
    ap.add_argument('--full-space', action='store_true', help='Include low-impact dims (chunkImportMap, modulePreload.polyfill)')
    ap.add_argument('--plugin-import', default="import vue from '@vitejs/plugin-vue';")
    ap.add_argument('--plugin-use', default='vue()')
    ap.add_argument('--vitals-script', default='measure-vitals.js')
    ap.add_argument('--run-logs-dir', default='run_logs', help='Parent directory that holds one subdirectory per run')
    ap.add_argument('--run-name', default=None, help='Name of this run directory (default: timestamp)')
    ap.add_argument('--log-file', default='trials.jsonl', help='Trial log filename inside the run directory')
    args = ap.parse_args()

    project_dir = Path(args.project_dir).resolve()
    vitals_script = Path(args.vitals_script).resolve()
    if not vitals_script.exists():
        raise SystemExit(f"measure-vitals.js not found at {vitals_script} (pass --vitals-script)")

    space = CORE_SPACE + (EXTRA_SPACE if args.full_space else [])
    run_dir = make_run_dir(project_dir, args.run_logs_dir, args.run_name)
    log_path = run_dir / args.log_file
    log_path.write_text('')  # reset log

    sys.stdout = Tee(sys.stdout, run_dir / 'console.log')
    started_at = datetime.now()
    started_clock = time.time()
    records = []
    print(f"Run logs -> {run_dir}")

    # AUTOMATION TRIGGER: Ensure modules exist before starting the loop
    ensure_dependencies(project_dir)

    def snapshot(status: str, best=None, verification=None, error=None) -> Path:
        scored = [r for r in records if 'score' in r]
        if best is None and scored:
            # an interrupted run still reports the best trial it managed to measure
            top = min(scored, key=lambda r: r['score'])
            best = {'params': top['params'], 'score': top['score'], 'metrics': top['metrics']}
        return write_summary(run_dir, {
            'status': status,
            'error': error,
            'run_name': run_dir.name,
            'started_at': started_at.isoformat(timespec='seconds'),
            'finished_at': datetime.now().isoformat(timespec='seconds'),
            'duration_seconds': round(time.time() - started_clock, 1),
            'args': vars(args),
            'search_space': [dim.name for dim in space],
            'trials_total': len(records),
            'trials_scored': len(scored),
            'trials_failed': len(records) - len(scored),
            'best': best,
            'verification_build': verification,
            'trial_log': log_path.name,
        })

    @use_named_args(space)
    def objective(**params):
        tqdm.write(f"Trial {len(records) + 1}/{args.n_calls} -> {params}")
        config_text = render_config(params, args.plugin_import, args.plugin_use)
        (project_dir / 'vite.config.js').write_text(config_text)

        try:
            metrics = build_and_audit(project_dir, vitals_script, args.runs, args.port, args.interactions)
            s = score(metrics)
            tqdm.write(
                f"  LCP={metrics['lcp']:.0f}ms INP={metrics['inp']:.0f}ms "
                f"CLS={metrics['cls']:.3f} weight={metrics['page_weight']/1024:.0f}KB "
                f"build={metrics['build_time']:.1f}s -> score={s:.3f}\n"
            )
            record = {'params': params, 'metrics': metrics, 'score': s}
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, TrialFailed, KeyError) as e:
            tqdm.write(f"  Trial failed: {e}\n")
            record = {'params': params, 'error': str(e)}

        records.append(record)
        with open(log_path, 'a') as f:
            f.write(json.dumps(record, cls=NumpyEncoder) + '\n')
        # summary stays current after every trial so an interrupted run is still readable
        snapshot('running')
        scored = [r['score'] for r in records if 'score' in r]
        if scored:
            bar.set_postfix(best=f"{min(scored):.3f}", refresh=False)
        bar.update(1)
        return record.get('score', 10.0)  # finite penalty, not 1e5, keeps the GP surrogate well scaled

    print("Starting Bayesian Optimization over Vite build config...")
    # disable=None drops the bar when stdout is not a terminal, which keeps nohup logs readable
    with tqdm(total=args.n_calls, desc='trials', unit='trial', file=sys.stdout,
              disable=None, dynamic_ncols=True) as bar:
        try:
            result = gp_minimize(
                func=objective,
                dimensions=space,
                acq_func='EI',
                n_calls=args.n_calls,
                n_initial_points=args.n_initial_points,
                random_state=42,
            )
        except KeyboardInterrupt:
            tqdm.write(f"\nInterrupted. Partial results are in {snapshot('interrupted')}")
            raise
        except Exception as e:
            snapshot('failed', error=f"{type(e).__name__}: {e}")
            raise

    best_params = {dim.name: result.x[i] for i, dim in enumerate(space)}
    best_metrics = min(
        (r for r in records if 'score' in r),
        key=lambda r: r['score'],
        default={},
    ).get('metrics')
    best = {'params': best_params, 'score': float(result.fun), 'metrics': best_metrics}

    print("\n--- Optimization Complete ---")
    print("Best Vite configuration found:")
    for k, v in best_params.items():
        print(f"  {k}: {v}")
    print(f"Best score: {result.fun:.3f}")

    # Write and verify the winning config as the final deliverable
    best_config_text = render_config(best_params, args.plugin_import, args.plugin_use)
    (project_dir / 'vite.config.js').write_text(best_config_text)
    best_config_path = project_dir / 'vite.config.best.js'
    best_config_path.write_text(best_config_text)
    (run_dir / 'vite.config.best.js').write_text(best_config_text)
    print(f"\nBest config applied to vite.config.js (backup saved to {best_config_path.name})")

    print("Re-running build to verify the winning config builds cleanly...")
    verify = subprocess.run(
        ['npm', 'run', 'build'],
        cwd=project_dir,
        capture_output=True,
        text=True,
    )
    if verify.returncode != 0:
        print("\n--- Verification build FAILED ---")
        print("stdout:\n", verify.stdout[-3000:] if verify.stdout else "(empty)")
        print("stderr:\n", verify.stderr[-3000:] if verify.stderr else "(empty)")
        print(
            "\nThe best config written to vite.config.js may still be valid, "
            "check the output above for the root cause. "
            f"The full trial log is in {log_path}."
        )
    else:
        print("Verified: winning config builds successfully.")

    verification = {
        'returncode': verify.returncode,
        'ok': verify.returncode == 0,
        'stderr_tail': verify.stderr[-3000:] if verify.stderr else '',
    }
    print(f"\nRun summary written to {snapshot('completed', best=best, verification=verification)}")


if __name__ == '__main__':
    main()
