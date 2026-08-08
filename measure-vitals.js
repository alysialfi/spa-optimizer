import puppeteer from 'puppeteer';
import { startFlow } from 'lighthouse';
import * as chromeLauncher from 'chrome-launcher';

// outlasts the 0.4s TransitionGroup in GalleryGrid and the 0.5s GSAP tweens, a click landing mid transition
const SETTLE_MS = 700;

// every target carries a real click listener, a click on inert markup never produces an INP sample
const INTERACTION_SEQUENCE = [
    { name: 'filter to Abstract', selector: 'nav button', index: 1 },
    { name: 'filter to Landscape', selector: 'nav button', index: 2 },
    { name: 'open artwork modal', selector: '.gallery-card', index: 0 },
    { name: 'close artwork modal', selector: 'div.fixed.z-50 button', index: 1 },
    { name: 'filter to Portrait', selector: 'nav button', index: 3 },
    { name: 'filter to All', selector: 'nav button', index: 0 },
];

// clicks by live coordinates rather than a held handle, a Vue update detaches the node mid step
async function clickTarget(page, target) {
    let found = 0;
    for (let attempt = 0; attempt < 3; attempt++) {
        const handles = await page.$$(target.selector);
        found = handles.length;
        const element = handles[target.index];
        if (!element) break;

        try {
            // center the element so the sticky nav cannot swallow the click
            await element.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
            await new Promise(r => setTimeout(r, 150));
            const box = await element.boundingBox();
            if (!box) continue;
            // real mouse input, a synthetic el.click() is untrusted and never counts toward INP
            await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
            await new Promise(r => setTimeout(r, SETTLE_MS));
            return;
        } catch (e) {
            if (attempt === 2) throw e;
        }
    }
    throw new Error(
        `interaction target unusable: ${target.name} (${target.selector} [${target.index}]), ` +
        `found ${found} match(es). The measured page changed, fix INTERACTION_SEQUENCE.`
    );
}

async function runAudit() {
    // 1. Parse arguments passed by vite_bo_tune.py
    const url = process.argv[2] || 'http://localhost:4173';
    const interactions = parseInt(process.argv[3], 10) || 4;

    // 2. Launch Chrome via chrome-launcher (optimized for Lighthouse)
    const chrome = await chromeLauncher.launch({
        chromeFlags: ['--headless', '--no-sandbox']
    });
    process.on('SIGTERM', async () => {
        console.error('SIGTERM in, shutting down Chrome...');
        if (chrome) await chrome.kill();
        process.exit(1);
    });

    try {
        // 3. Connect Puppeteer to the SAME Chrome instance Lighthouse will use
        const browser = await puppeteer.connect({
            browserURL: `http://localhost:${chrome.port}`
        });
        const page = await browser.newPage();

        // 4. Start a Lighthouse User Flow bound to this exact Puppeteer page.
        //    This is what makes Lighthouse "see" the same session Puppeteer interacts with,
        //    instead of spinning up its own disconnected navigation.
        const flow = await startFlow(page, {
            config: {
                extends: 'lighthouse:default',
                settings: { onlyCategories: ['performance'] },
            },
        });

        // 5. Navigate step — captures LCP, CLS, page weight, etc. (load-time metrics)
        await flow.navigate(url, { stepName: 'Initial navigation' });

        // let the hero entrance animations finish outside the traced window so they are not charged to INP
        await new Promise(r => setTimeout(r, SETTLE_MS));

        // 6. Timespan step captures interaction metrics because the clicks happen inside the traced window
        await flow.startTimespan({ stepName: 'Simulated user interactions' });
        for (let i = 0; i < interactions; i++) {
            await clickTarget(page, INTERACTION_SEQUENCE[i % INTERACTION_SEQUENCE.length]);
        }
        await flow.endTimespan();

        // 7. Compile the flow result — contains one LHR per step
        const flowResult = await flow.createFlowResult();
        const navigationLhr = flowResult.steps[0].lhr;   // 'Initial navigation'
        const timespanLhr = flowResult.steps[1].lhr;     // 'Simulated user interactions'

        // 8. null means the audit produced no value, never 0, because 0 is the best possible score
        const numeric = (lhr, auditId) => {
            const value = lhr.audits[auditId]?.numericValue;
            return typeof value === 'number' && Number.isFinite(value) ? value : null;
        };

        const lcp = numeric(navigationLhr, 'largest-contentful-paint');
        const cls = numeric(navigationLhr, 'cumulative-layout-shift');
        const pageWeightBytes = numeric(navigationLhr, 'total-byte-weight');

        // TBT is reported beside INP as a diagnostic, it is a different metric so it never substitutes
        const inp = numeric(timespanLhr, 'interaction-to-next-paint');
        const tbt = numeric(timespanLhr, 'total-blocking-time');

        // 9. Format the output exactly as the Python script expects
        const result = {
            lcp: lcp,
            inp: inp,
            cls: cls,
            pageWeightBytes: pageWeightBytes,
            tbt: tbt
        };

        // Print ONLY the JSON to standard output so Python's splitlines()[-1] parses it cleanly
        console.log(JSON.stringify(result));

        await browser.disconnect();
    } catch (error) {
        console.error('Audit execution failed:', error);
        if (chrome) await chrome.kill(); // Ensure Chrome is killed before exiting
        process.exit(1);
    } finally {
        if (chrome) await chrome.kill();
    }
}

runAudit();