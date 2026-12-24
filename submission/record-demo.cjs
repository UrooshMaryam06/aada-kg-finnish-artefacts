/* Run with Node and Playwright Chromium installed. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
(async () => {
  const origin = 'https://aada-discovery.pages.dev';
  const browser = await chromium.launch();
  const routes = ['/', '/artefacts', '/artefacts/KM_347', '/map', '/knowledge-graph', '/queries', '/research/reasoning', '/insights', '/research/linked-data', '/about', '/data', '/help'];
  try {
    for (const width of [320, 1440]) {
      const context = await browser.newContext({viewport:{width,height:900}});
      const page = await context.newPage();
      for (const route of routes) {
        const response = await page.goto(origin + route);
        assert(response.ok(), route + ' HTTP ' + response.status());
        await page.locator('main h1').waitFor();
        assert(!await page.locator('main .error').count(), 'Page error: ' + route);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth), 'Overflow: ' + route);
      }
      await context.close();
    }
    async function walkthrough(page, hold) {
      const pause = () => page.waitForTimeout(hold);
      await page.goto(origin);
      const search = page.getByRole('searchbox',{name:'Search records'});
      await search.fill('KM_347'); await pause(); await search.press('Enter');
      const card = page.locator('.entry').filter({hasText:'Stone adze'}).first();
      await card.waitFor();
      async function photo(container) {
        const image = container.locator('.archive-photo image').first();
        await image.waitFor({state:'attached', timeout:10000});
        const href = await image.getAttribute('href');
        const response = await page.request.get(new URL(href,origin).href);
        assert(response.ok(), 'Photo sheet unavailable');
        return container.locator('.archive-photo').getAttribute('viewBox');
      }
      const resultPhoto = await photo(card); await pause(); await card.click();
      await page.getByRole('heading',{name:'Stone adze',exact:true}).waitFor();
      assert((await page.locator('.record-photo').innerText()).includes('KM 347'));
      assert.equal(await photo(page.locator('.record-photo')),resultPhoto); await pause();
      await page.goto(origin+'/map'); await page.locator('.leaflet-overlay-pane canvas').waitFor(); await pause();
      await page.goto(origin+'/knowledge-graph'); await page.locator('[data-node]').first().click(); await pause();
      await page.goto(origin+'/queries?cq=4&municipality=Turku&run=1');
      await page.locator('#answer table').waitFor(); await pause();
    }
    const preflight = await browser.newPage();
    await walkthrough(preflight,0); await preflight.close();
    const recording = await browser.newContext({viewport:{width:1440,height:900},recordVideo:{dir:'demo-output',size:{width:1440,height:900}}});
    const page = await recording.newPage();
    await walkthrough(page,3500);
    const video = page.video(); await recording.close();
    await fs.mkdir('demo-output',{recursive:true}); await video.saveAs('demo-output/AADA-demo.webm');
    console.log('PASS · demo-output/AADA-demo.webm');
  } finally { await browser.close(); }
})().catch(error=>{ console.error(error.message);process.exitCode=1; });
