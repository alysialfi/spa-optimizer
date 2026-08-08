import puppeteer from 'puppeteer';
import { startFlow } from 'lighthouse';
import * as chromeLauncher from 'chrome-launcher';

async function runAudit() {
    // 1. Parse arguments passed by vite_bo_tune.py
    const url = process.argv[2] || 'http://localhost:4173';
    const interactions = parseInt(process.argv[3], 10) || 4;

    // 2. Launch Chrome via chrome-launcher (optimized for Lighthouse)
    const chrome = await chromeLauncher.launch({
        chromeFlags: ['--headless', '--no-sandbox']
    });
    process.on('SIGTERM', async () => {
        console.log('SIGTERM in, shutting down Chrome...');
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

        // 6. Timespan step — captures REAL interaction metrics (including INP)
        //    because the clicks now happen INSIDE the traced window Lighthouse is watching.
        await flow.startTimespan({ stepName: 'Simulated user interactions' });
        for (let i = 0; i < interactions; i++) {
            await page.mouse.click(200, 200 + (i * 20));
            await new Promise(r => setTimeout(r, 200));
        }
        await flow.endTimespan();

        // 7. Compile the flow result — contains one LHR per step
        const flowResult = await flow.createFlowResult();
        const navigationLhr = flowResult.steps[0].lhr;   // 'Initial navigation'
        const timespanLhr = flowResult.steps[1].lhr;     // 'Simulated user interactions'

        // 8. Extract metrics from the correct step for each metric type.
        //    LCP / CLS / page weight are load-time metrics -> navigation step.
        //    INP is an interaction metric -> timespan step, where the clicks actually happened.
        const lcp = navigationLhr.audits['largest-contentful-paint']?.numericValue || 0;
        const cls = navigationLhr.audits['cumulative-layout-shift']?.numericValue || 0;
        const pageWeightBytes = navigationLhr.audits['total-byte-weight']?.numericValue || 0;

        const inp = timespanLhr.audits['interaction-to-next-paint']?.numericValue
                 || timespanLhr.audits['total-blocking-time']?.numericValue
                 || 0;

        // 9. Format the output exactly as the Python script expects
        const result = {
            lcp: lcp,
            inp: inp,
            cls: cls,
            pageWeightBytes: pageWeightBytes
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