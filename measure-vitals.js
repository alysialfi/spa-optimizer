import puppeteer from 'puppeteer';
import lighthouse from 'lighthouse';
import * as chromeLauncher from 'chrome-launcher';

async function runAudit() {
    // 1. Parse arguments passed by vite_bo_tune.py
    const url = process.argv[2] || 'http://localhost:4173';
    const interactions = parseInt(process.argv[3], 10) || 4;

    // 2. Launch Chrome via chrome-launcher (optimized for Lighthouse)
    const chrome = await chromeLauncher.launch({
        chromeFlags: ['--headless']
    });

    const options = {
        logLevel: 'silent',
        output: 'json',
        onlyCategories: ['performance'],
        port: chrome.port,
    };

    try {
        // 3. Connect Puppeteer to the launched Chrome instance to simulate interactions
        const browser = await puppeteer.connect({
            browserURL: `http://localhost:${chrome.port}`
        });
        const page = await browser.newPage();
        
        // We load the page via Puppeteer first to perform our simulated interactions
        await page.goto(url, { waitUntil: 'networkidle2' });

        // Simulate user interactions to generate an INP score
        for (let i = 0; i < interactions; i++) {
            // Clicking near the center of the screen, or you can target a specific Vue button like 'button.add-to-cart'
            await page.mouse.click(200, 200 + (i * 20));
            await new Promise(r => setTimeout(r, 200));
        }

        // 4. Run the Lighthouse audit on the warmed-up, interacted page
        const runnerResult = await lighthouse(url, options);
        
        // 5. Extract the specific metrics required by your Python objective function
        const audits = runnerResult.lhr.audits;
        
        const lcp = audits['largest-contentful-paint']?.numericValue || 0;
        const cls = audits['cumulative-layout-shift']?.numericValue || 0;
        const pageWeightBytes = audits['total-byte-weight']?.numericValue || 0;
        
        // Lighthouse natively surfaces INP in newer versions under this key. 
        // If it's missing (due to a lack of meaningful main-thread blocking during our clicks), we fallback to Total Blocking Time.
        const inp = audits['interaction-to-next-paint']?.numericValue 
                 || audits['total-blocking-time']?.numericValue 
                 || 0;

        // 6. Format the output exactly as the Python script expects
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
        process.exit(1);
    } finally {
        await chrome.kill();
    }
}

runAudit();