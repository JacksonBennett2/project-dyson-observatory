import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
await fs.mkdir("artifacts", { recursive: true });
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--enable-webgl", "--ignore-gpu-blocklist", "--use-gl=angle", "--use-angle=swiftshader"] });
const failures = [];
const consoleErrors = [];
const recordErrors = page => {
  page.on("pageerror", error => failures.push(error.stack || error.message));
  page.on("console", message => { if (message.type() === "error") consoleErrors.push(message.text()); });
};
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 960 }, acceptDownloads: true });
  recordErrors(page);
  await page.goto("http://127.0.0.1:8000/explore/", { waitUntil: "domcontentloaded", timeout: 60000 });
  const explorerSource = await (await page.request.get("http://127.0.0.1:8000/explore/")).text();
  assert.match(explorerSource, /opacity:\.9,depthWrite:false,depthTest:true,toneMapped:false/, "illustrative background stars must depth-test against opaque planets");
  assert.match(explorerSource, /opacity:\.09,depthWrite:false,depthTest:true/, "flight streaks must be subtle and occluded by solid objects");
  assert.match(explorerSource, /\.warp-streaks\.active\{opacity:\.16\}/, "screen-space warp overlay must remain subdued");
  await page.locator("#space canvas").waitFor({ state: "visible", timeout: 45000 });
  await page.waitForTimeout(3500);
  await page.screenshot({ path: "artifacts/desktop-init-diagnostic.png", fullPage: false });
  if (failures.length) throw new Error("Explorer initialization JavaScript errors: " + failures.join(" | ") + " · console: " + consoleErrors.join(" | "));
  const canvasBox = await page.locator("#space canvas").boundingBox();
  assert(canvasBox && canvasBox.width > 1000 && canvasBox.height > 700, "desktop WebGL canvas should fill the flight deck");
  assert.equal((await page.locator("#objectName").textContent()).trim(), "Earth", "explorer should begin at Earth");
  await page.screenshot({ path: "artifacts/desktop-earth.png", fullPage: false });

  // Check destination frame transitions and ordinary orbit/zoom input.
  await page.locator('[data-dest="deep"]').click();
  await page.waitForFunction(() => document.querySelector(".kicker")?.textContent.includes("INTERSTELLAR"), null, { timeout: 5000 }).catch(() => { throw new Error("Deep-space destination click did not switch frames. Kicker=" + document.querySelector(".kicker")?.textContent + " · object=" + document.querySelector("#objectName")?.textContent + " · page errors=" + failures.join(" | ") + " · console=" + consoleErrors.join(" | ")); });
  await page.waitForTimeout(1550);
  await page.locator('[data-dest="mars"]').click();
  await page.waitForFunction(() => document.querySelector("#objectName")?.textContent === "Mars");
  await page.waitForTimeout(1550);
  await page.locator('[data-dest="earth"]').click();
  await page.waitForFunction(() => document.querySelector(".kicker")?.textContent.includes("SOLAR SYSTEM"));
  await page.waitForTimeout(1550);
  const canvas = page.locator("#space canvas");
  await canvas.hover({ position: { x: 600, y: 420 } });
  await page.mouse.down();
  await page.mouse.move(710, 470, { steps: 8 });
  await page.mouse.up();
  await page.mouse.wheel(0, -220);
  await page.waitForTimeout(500);
  await page.screenshot({ path: "artifacts/desktop-orbit.png", fullPage: false });

  // Test starship mode, forward thrust, warp hold/release, and return to normal navigation.
  await page.locator(".toolbar").evaluate(el => { el.scrollLeft = el.scrollWidth; });
  await page.locator("#enterpriseBtn").click();
  await page.locator("#enterpriseHud").waitFor({ state: "visible" });
  const headingBefore = await page.locator("#flightAttitude").textContent();
  const headingBeforeDeg = Number(headingBefore.match(/HEADING (\d+)/)[1]);
  const flightCanvasBox = await canvas.boundingBox();
  await page.mouse.move(flightCanvasBox.x + flightCanvasBox.width * .5, flightCanvasBox.y + flightCanvasBox.height * .5);
  await page.mouse.down();
  await page.mouse.move(flightCanvasBox.x + flightCanvasBox.width * .5 + 90, flightCanvasBox.y + flightCanvasBox.height * .5, { steps: 12 });
  await page.mouse.up();
  await page.waitForTimeout(700);
  const headingAfter = await page.locator("#flightAttitude").textContent();
  const headingAfterDeg = Number(headingAfter.match(/HEADING (\d+)/)[1]);
  const headingDelta = Math.abs(((headingAfterDeg - headingBeforeDeg + 540) % 360) - 180);
  assert(headingDelta > 2, "dragging the flight view should steer the ship heading");
  await page.keyboard.down("ArrowUp");
  await page.waitForTimeout(700);
  const pitchWhileHeldText = await page.locator("#flightAttitude").textContent();
  const pitchWhileHeld = Number(pitchWhileHeldText.match(/PITCH (-?\d+)/)[1]);
  assert(pitchWhileHeld > 2, "ArrowUp should pitch the ship upward; observed " + pitchWhileHeldText);
  await page.keyboard.up("ArrowUp");
  await page.waitForTimeout(150);
  await page.keyboard.down("w");
  await page.waitForTimeout(1200);
  const cruise = await page.locator("#flightSpeed").textContent();
  assert.match(cruise, /CRUISE · [0-9]/, "W should produce forward cruise movement");
  assert(Number(cruise.match(/[0-9.]+/)[0]) > 0.3, "W should build measurable forward speed");
  await page.keyboard.down("Space");
  await page.waitForFunction(() => document.querySelector("#warpStreaks")?.classList.contains("active"));
  await page.waitForTimeout(350);
  await page.screenshot({ path: "artifacts/desktop-warp.png", fullPage: false });
  await page.keyboard.up("Space");
  await page.waitForFunction(() => !document.querySelector("#warpStreaks")?.classList.contains("active"));
  await page.keyboard.up("w");
  await page.waitForFunction(() => document.querySelector("#toast")?.textContent.includes("FLIGHT HALTED") && document.querySelector("#toast")?.textContent.includes("EARTH"), null, { timeout: 5000 }).catch(() => { throw new Error("Warp flight should stop at Earth's solid surface instead of passing through it. Toast=" + document.querySelector("#toast")?.textContent); });
  await page.locator("#enterpriseBtn").click();
  await page.locator("#enterpriseHud").waitFor({ state: "hidden" });
  await page.locator('[data-dest="moon"]').click();
  await page.waitForFunction(() => document.querySelector("#objectName")?.textContent === "Moon");
  await page.locator("#courseBtn").click();
  await page.waitForFunction(() => document.querySelector("#toast")?.textContent.includes("ARRIVAL · Moon"), null, { timeout: 9000 }).catch(() => { throw new Error("Selected Solar System destination should be reachable with Set course. Toast=" + document.querySelector("#toast")?.textContent); });
  await page.keyboard.down("w");
  await page.waitForFunction(() => document.querySelector("#toast")?.textContent.includes("FLIGHT HALTED") && document.querySelector("#toast")?.textContent.includes("MOON"), null, { timeout: 3000 }).catch(() => { throw new Error("Autopilot should stop at a safe standoff outside the Moon. Toast=" + document.querySelector("#toast")?.textContent); });
  await page.keyboard.up("w");
  await page.locator("#enterpriseBtn").click();
  await page.locator("#enterpriseHud").waitFor({ state: "hidden" });
  await page.locator(".toolbar").evaluate(el => { el.scrollLeft = 0; });

  // Load the public catalogue and test target comparison plus investigation workflow.
  await page.locator("#researchCatalogBtn").click();
  await page.waitForFunction(() => document.querySelector("#researchCatalogCount")?.textContent.includes("48"), null, { timeout: 30000 });
  const usablePicks = page.locator(".research-target-row .compare-pick:not(:disabled)");
  assert(await usablePicks.count() >= 2, "at least two public targets should have usable measured flux");
  await usablePicks.nth(0).click();
  await usablePicks.nth(1).click();
  await page.locator("#comparisonLabBtn").click();
  await page.locator("#comparisonLab").waitFor({ state: "visible" });
  assert.equal(await page.locator(".comparison-table tbody tr").count(), 2, "comparison lab should show two selected targets");
  await page.locator("#comparisonClose").click();
  await page.locator("#researchCatalogBtn").click();

  await page.locator(".research-target-row > button:not(.compare-pick)").first().click();
  await page.waitForFunction(() => document.querySelector("#objectType")?.textContent.includes("AllWISE"));
  await page.waitForTimeout(1700); // Allow the selected AllWISE sky-direction camera flight to finish before opening the workbench.
  await page.locator("#investigationBtn").click();
  await page.locator("#investigationPanel").waitFor({ state: "visible" });
  await page.locator("#investigationWorkspace").waitFor({ state: "visible" });
  assert.equal(await page.locator("#investigationBands .investigation-band").count(), 4, "investigation mode should show all four WISE bands");
  const checks = page.locator("[data-review]");
  assert.equal(await checks.count(), 4, "investigation should provide four evidence checks");
  for (let index = 0; index < await checks.count(); index++) await checks.nth(index).evaluate(el => { el.checked = true; el.dispatchEvent(new Event("change", { bubbles: true })); });
  assert.match(await page.locator("#investigationProgressLabel").textContent(), /4 of 4/);
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.locator("#investigationExport").click()
  ]);
  const exportPath = path.join("artifacts", download.suggestedFilename());
  await download.saveAs(exportPath);
  const review = JSON.parse(await fs.readFile(exportPath, "utf8"));
  assert.equal(review.record_type, "Project Dyson Observatory local investigation review");
  assert.equal(review.source.physical_distance, "unknown");
  assert.equal(review.evidence_checks.photometry, true);
  assert(review.interpretation_guardrails.some(item => item.includes("physical association")));
  const investigationDesktopBox = await page.locator("#investigationPanel").boundingBox();
  const heroDesktopBox = await page.locator(".hero").boundingBox();
  assert(investigationDesktopBox && heroDesktopBox && investigationDesktopBox.y >= heroDesktopBox.y + heroDesktopBox.height, "desktop investigation panel should not cover the hero copy");
  await page.screenshot({ path: "artifacts/desktop-investigation.png", fullPage: false });
  await page.close(); // Release the desktop WebGL context before creating the mobile flight-deck page.

  // Mobile viewport: ensure the ship's touch controls fit and actually thrust/warp.
  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, acceptDownloads: true });
  recordErrors(mobile);
  await mobile.goto("http://127.0.0.1:8000/explore/", { waitUntil: "commit", timeout: 60000 });
  await mobile.locator("#space canvas").waitFor({ state: "visible", timeout: 45000 });
  await mobile.waitForTimeout(2500);
  const mobileCanvas = await mobile.locator("#space canvas").boundingBox();
  assert(mobileCanvas && mobileCanvas.width >= 380, "mobile canvas should fill the viewport width");
  await mobile.locator(".toolbar").evaluate(el => { el.scrollLeft = el.scrollWidth; });
  await mobile.locator("#enterpriseBtn").click();
  await mobile.locator("#flightPad").waitFor({ state: "visible", timeout: 10000 });
  const mobileHeadingBefore = Number((await mobile.locator("#flightAttitude").textContent()).match(/HEADING (\d+)/)[1]);
  const mobileCanvasBox = await mobile.locator("#space canvas").boundingBox();
  await mobile.locator("#space canvas").evaluate((el, p) => {
    el.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, button: 0, pointerId: 44, pointerType: "touch", clientX: p.x, clientY: p.y }));
    el.dispatchEvent(new PointerEvent("pointermove", { bubbles: true, button: 0, pointerId: 44, pointerType: "touch", clientX: p.x + 70, clientY: p.y }));
    el.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, button: 0, pointerId: 44, pointerType: "touch", clientX: p.x + 70, clientY: p.y }));
  }, { x: mobileCanvasBox.x + 80, y: mobileCanvasBox.y + 180 });
  await mobile.waitForTimeout(700);
  const mobileHeadingAfter = Number((await mobile.locator("#flightAttitude").textContent()).match(/HEADING (\d+)/)[1]);
  const mobileHeadingDelta = Math.abs(((mobileHeadingAfter - mobileHeadingBefore + 540) % 360) - 180);
  assert(mobileHeadingDelta > 2, "touch-dragging the flight view should steer the ship heading");
  const pitchUp = mobile.locator('[data-flight="pitchUp"]');
  await pitchUp.evaluate(el => el.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 45 })));
  await mobile.waitForTimeout(700);
  const mobilePitchText = await mobile.locator("#flightAttitude").textContent();
  const mobilePitch = Number(mobilePitchText.match(/PITCH (-?\d+)/)[1]);
  assert(mobilePitch > 2, "touch pitch-up control should raise the ship's nose; observed " + mobilePitchText);
  await pitchUp.evaluate(el => el.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 45 })));
  await mobile.waitForTimeout(150);
  assert.equal(await mobile.locator("#toast").evaluate(el => el.classList.contains("show")), false, "mobile flight HUD should not be covered by a duplicate toast");
  const padBox = await mobile.locator("#flightPad").boundingBox();
  assert(padBox && padBox.x >= 0 && padBox.y >= 0 && padBox.x + padBox.width <= 390 && padBox.y + padBox.height <= 844, "touch flight pad should remain inside the mobile viewport");
  assert.equal(await mobile.locator(".hero").isVisible(), false, "mobile flight mode should clear the hero from the flight deck");
  assert.equal(await mobile.locator(".name-search").isVisible(), false, "mobile flight mode should hide the object search overlay");
  assert.equal(await mobile.locator(".hint").isVisible(), false, "mobile flight mode should hide the non-flight navigation hint");
  const mobileReadoutBox = await mobile.locator(".readout").boundingBox();
  assert(mobileReadoutBox && mobileReadoutBox.y + mobileReadoutBox.height <= padBox.y, "mobile destination readout should not overlap the touch flight pad");
  assert(mobileReadoutBox.x + mobileReadoutBox.width <= 220 && mobileReadoutBox.y + mobileReadoutBox.height < 420, "mobile destination readout should stay in the upper-left flight-deck margin rather than cover the ship");
  const forward = mobile.locator('[data-flight="forward"]');
  await forward.evaluate(el => el.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 1 })));
  await mobile.waitForTimeout(1200);
  const mobileCruise = await mobile.locator("#flightSpeed").textContent();
  assert.match(mobileCruise, /CRUISE · [0-9]/, "touch forward should accelerate the ship");
  assert(Number(mobileCruise.match(/[0-9.]+/)[0]) > 0.3, "touch forward should build measurable speed");
  await forward.evaluate(el => el.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 1 })));
  const warp = mobile.locator('[data-flight="warp"]');
  await warp.evaluate(el => el.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 2 })));
  await mobile.waitForFunction(() => document.querySelector("#warpStreaks")?.classList.contains("active"));
  await mobile.waitForTimeout(350);
  await mobile.screenshot({ path: "artifacts/mobile-flight.png", fullPage: false });
  await warp.evaluate(el => el.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, cancelable: true, pointerType: "touch", pointerId: 2 })));
  await mobile.locator("#enterpriseBtn").click();
  await mobile.screenshot({ path: "artifacts/mobile-earth.png", fullPage: false });
  await mobile.locator(".toolbar").evaluate(el => { el.scrollLeft = 0; });
  await mobile.locator("#researchCatalogBtn").click();
  await mobile.waitForFunction(() => document.querySelector("#researchCatalogCount")?.textContent.includes("48"), null, { timeout: 30000 });
  await mobile.locator(".research-target-row > button:not(.compare-pick)").first().click();
  await mobile.waitForFunction(() => document.querySelector("#objectType")?.textContent.includes("AllWISE"));
  await mobile.locator("#investigationBtn").click();
  await mobile.locator("#investigationPanel").waitFor({ state: "visible" });
  const investigationBox = await mobile.locator("#investigationPanel").boundingBox();
  assert(investigationBox && investigationBox.x >= 0 && investigationBox.y >= 0 && investigationBox.x + investigationBox.width <= 390 && investigationBox.y + investigationBox.height <= 844, "mobile investigation workbench should fit the viewport");
  await mobile.screenshot({ path: "artifacts/mobile-investigation.png", fullPage: false });

  assert.deepEqual(failures, [], "browser should not raise uncaught JavaScript errors");
  console.log("PASS: Earth-first render, solar/interstellar frame switching, orbit/zoom input, desktop flight, warp hold/release, target comparison, evidence review/export, mobile touch flight and viewport fit.");
  console.log("Screenshots and exported review JSON saved in artifacts/.");
} finally {
  await browser.close();
}
