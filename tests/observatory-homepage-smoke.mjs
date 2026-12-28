import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--enable-webgl", "--ignore-gpu-blocklist", "--use-gl=angle", "--use-angle=swiftshader"] });
try {
  for (const viewport of [{ width: 1440, height: 960 }, { width: 390, height: 844 }]) {
    const page = await browser.newPage({ viewport, deviceScaleFactor: viewport.width < 500 ? 2 : 1, isMobile: viewport.width < 500, hasTouch: viewport.width < 500 });
    const pageErrors = [];
    const moduleErrors = [];
    page.on("pageerror", error => pageErrors.push(error.message));
    page.on("console", message => { if (message.type() === "error") moduleErrors.push(message.text()); });
    await page.goto("http://127.0.0.1:8000/", { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.waitForFunction(() => document.querySelector("#mSources")?.textContent.trim() !== "—", null, { timeout: 30000 });
    assert.equal((await page.locator("#mSources").textContent()).trim(), "48", "homepage should render the public 48-source snapshot");
    assert.equal((await page.locator("#count").textContent()).trim(), "48 audited sources", "catalogue count should leave its loading state");
    assert.equal((await page.locator("#liveState").textContent()).trim(), "Snapshot verified", "homepage should verify the loaded snapshot");
    await page.waitForFunction(() => {
      const canvas = document.querySelector("#universe");
      const gl = canvas?.getContext("webgl2") || canvas?.getContext("webgl");
      return !!gl;
    }, null, { timeout: 15000 });
    assert.deepEqual(pageErrors, [], "homepage must not raise uncaught JavaScript errors");
    assert(!moduleErrors.some(message => /importmap|bare specifier|three|module script/i.test(message)), "homepage must not report module/import-map errors: " + moduleErrors.join(" | "));
    await page.close();
  }
  console.log("PASS: homepage snapshot data and WebGL initialize on desktop and mobile.");
} finally {
  await browser.close();
}
