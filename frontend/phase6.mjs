import { chromium } from "playwright";
import assert from "node:assert/strict";
import { createServer } from "vite";
import { mkdir } from "node:fs/promises";
const vite = await createServer({
  server: { host: "127.0.0.1", port: 15173, strictPort: true },
});
await vite.listen();
const browser = await chromium.launch();
try {
  const url = "http://127.0.0.1:15173/";
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.setDefaultTimeout(5000);
  const button = (name) => page.getByRole("button", { name, exact: true });
  const click = async (name) => {
    await button(name).first().click();
    await idle();
  };
  const idle = async () =>
    page.locator("fieldset:not([disabled])").first().waitFor();
  const shot = async (name) => {
    await page.evaluate(() => document.fonts.ready);
    await page.waitForLoadState("networkidle");
    if(!process.env.RIBBON_REGRESSION)await page.screenshot({
      path: "../portfolio/screenshots/phase6_" + name + ".png",
    });
  };
  const fits = async () =>
    assert(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          [
            ...document.querySelectorAll(
              ".shop button,.shop input,.shop textarea",
            ),
          ]
            .filter((e) => e.offsetWidth)
            .every((e) => e.getBoundingClientRect().right <= innerWidth + 1),
      ),
    );
  await mkdir("../portfolio/screenshots", { recursive: true });
  await page.goto(url);
  await idle();
  for (const width of [360, 390, 430, 768, 1280, 1440]) {
    await page.setViewportSize({ width, height: width < 500 ? 844 : 960 });
    await fits();
    if ([390, 1440].includes(width)) await shot("home_" + width);
  }
  console.log("home passed");
  await page.setViewportSize({ width: 390, height: 844 });
  await click("Find a gift");
  await click("Mom loves gardening, under $60");
  await shot("chat");
  await click("Show gift ideas");
  await shot("discovery");
  assert.equal(
    await page
      .locator(".swipe")
      .evaluate((e) => getComputedStyle(e).animationName),
    "none",
  );
  assert.match(
    await page.locator(".swipe").getAttribute("aria-label"),
    /Left arrow/,
  );
  for (const width of [360, 430, 768, 1280, 1440, 390]) {
    await page.setViewportSize({ width, height: 844 });
    await fits();
  }
  const expected = [
    "Dawn Gardening gloves",
    "Coastal Watering can",
    "Forest Garden tools set",
    "Ceramic planter",
    "Midnight Balcony planter",
  ];
  const touch = await context.newCDPSession(page);
  async function swipe(direction) {
    const rect = await page.locator(".swipe").boundingBox();
    for (const [type, x] of [
      ["touchStart", 190],
      ["touchMove", 190 + direction * 100],
      ["touchEnd", 0],
    ]) {
      await touch.send("Input.dispatchTouchEvent", {
        type,
        touchPoints: x ? [{ x, y: rect.y + 80 }] : [],
      });
    }
  }
  for (const [i, name] of expected.entries()) {
    const card = page.locator(".swipe");
    await card.getByText(name, { exact: true }).waitFor();
    await fits();
    if (i === 0 || i === 1) await swipe(i === 0 ? 1 : -1);
    if (i === 2) await click("Super-like");
    if (i === 3) await card.press("ArrowRight");
    if (i === 4) {
      await page.getByLabel("Optional pass reason").selectOption("");
      await click("Pass");
    }
    await page.getByText(new RegExp(i + 1 + " reviewed")).waitFor();
  }
  await click("Liked (3)");
  await click("Review picks");
  await fits();
  assert.deepEqual(await page.locator(".finals h2").allTextContents(), [
    expected[2],
    expected[3],
    expected[0],
  ]);
  await click("Select gift");
  await page.reload();
  await idle();
  await click("Continue shopping for mother");
  await button("Selected").waitFor();
  await page.setViewportSize({ width: 1280, height: 920 });
  await shot("final");
  await click("Keep exploring");
  await click("Edit request");
  await page.getByLabel("Gift request").fill("Under $1");
  await click("Send message");
  await click("Show gift ideas");
  await page.getByText(/No gifts meet/).waitFor();
  console.log("discovery passed");
  await page.setViewportSize({ width: 390, height: 844 });
  await click("Recipients");
  await click("Enable recipient memory");
  const expand = async (name) =>
    page.locator("summary").filter({ hasText: name }).click();
  const fill = async (name, v) =>
    page.locator("input[name=" + name + "]:visible").fill(v);
  const save = async () => {
    await page.locator("details[open] form button:visible").last().click();
    await idle();
  };
  await expand("New recipient");
  await fill("name", "Ava");
  await fill("relationship", "mother");
  await save();
  await expand("Edit profile");
  await fill("nickname", "Mama");
  await save();
  await expand("Memory & reminders");
  await page.getByLabel("In-app reminders").check();
  await click("Save settings");
  await expand("Add occasion");
  await fill("kind", "Birthday");
  await fill("month", "8");
  await fill("day", "22");
  await save();
  await page.getByText("Ava · Birthday").waitFor();
  await fits();
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot("profile");
  await click("Home");
  await click("Start gifting");
  await page.getByLabel("Gift request").fill("She loves gardening, under $60");
  await click("Send message");
  await click("Show gift ideas");
  await click("Like");
  await click("Review picks");
  await click("Select gift");
  await click("Save idea & suggestions for Ava");
  await page.getByText(/· Saved ·/).waitFor();
  await page.reload();
  await idle();
  await click("My Gifts");
  await page.getByText(/· Saved ·/).waitFor();
  await fits();
  await click("Recipients");
  await expand("Memory & reminders");
  page.once("dialog", (d) => d.accept());
  await click("Delete all guest data");
  await button("Enable recipient memory").waitFor();
  await page.route("**/api/sessions", (route) => route.abort());
  await click("Gift Assistant");
  await click("Browse all gifts");
  await page.getByRole("alert").waitFor();
  await page.unroute("**/api/sessions");
  await click("Refresh");
  await click("Browse all gifts");
  await page.locator(".swipe").waitFor();
  const tab = await context.newPage();
  await tab.goto(url);
  await tab.locator("fieldset:not([disabled])").waitFor();
  assert.equal(await tab.getByText(/Continue shopping/).count(), 0);
  await tab.setContent('<iframe title="Shop" src="' + url + '"></iframe>');
  await tab
    .frameLocator("iframe")
    .getByText(/Open in a new tab for saved profiles/)
    .waitFor();
  await tab.goto(url + "analysis");
  await tab.setViewportSize({ width: 1280, height: 960 });
  await tab.getByText("Analytical demo").waitFor();
  await tab.getByLabel("Gift request").fill("Mom loves gardening, under $60");
  await tab.getByRole("button", { name: "Send", exact: true }).click();
  await tab.getByRole("button", { name: "Start recommendations" }).click();
  await tab
    .getByText(/Dawn Gardening gloves/)
    .first()
    .waitFor();
  await tab
    .getByText(/Score .*inspect inputs/)
    .first()
    .click();
  await tab.evaluate(() =>
    window.scrollTo(
      0,
      document.querySelector("fieldset:last-of-type")?.parentElement
        ?.offsetTop ?? 0,
    ),
  );
  if(!process.env.RIBBON_REGRESSION)await tab.screenshot({
    path: "../portfolio/screenshots/phase6_analysis.png",
  });
  const luminance = (rgb) =>
    rgb
      .map((x) => x / 255)
      .map((x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4))
      .reduce((s, x, i) => s + x * [0.2126, 0.7152, 0.0722][i], 0);
  for (const [fg, bg] of [
    [
      [7, 78, 200],
      [255, 255, 255],
    ],
    [
      [17, 41, 85],
      [255, 218, 93],
    ],
    [
      [82, 99, 125],
      [255, 255, 255],
    ],
  ]) {
    const ratio = (luminance(bg) + 0.05) / (luminance(fg) + 0.05);
    assert(ratio > 4.5);
    console.log("contrast", ratio.toFixed(2));
  }
  assert.deepEqual(errors, []);
  console.log("Journey passed");
} finally {
  await browser.close();
  await vite.close();
}
