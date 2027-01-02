import { chromium } from "playwright";
import assert from "node:assert/strict";
import { preview } from "vite";
const host = "127.0.0.1";
const site = await preview({
  preview: {
    host,
    port: 15173,
    strictPort: true,
    proxy: { "/api": "http://127.0.0.1:18080" },
  },
});
const browser = await chromium.launch();
try {
  const url = "http://127.0.0.1:15173/";
  const mobile = {
    viewport: { width: 390, height: 880 },
    reducedMotion: "reduce",
  };
  const shopper = await browser.newPage(mobile);
  const reviewer = await browser.newPage(mobile);
  const errors = [];
  for (const p of [shopper, reviewer]) {
    p.setDefaultTimeout(5500);
    p.on("pageerror", () => errors.push("page error"));
  }
  const click = async (name, p = shopper) =>
    p.getByRole("button", { name, exact: true }).first().click();
  const expand = (name) =>
    shopper.locator("summary").filter({ hasText: name }).first().click();
  const shot = async (p, name) => {
    await p.evaluate(() => document.fonts.ready);
    await p.waitForLoadState("networkidle");
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await p.screenshot({
      path: "../portfolio/screenshots/phase7_" + name + ".png",
    });
  };
  const shortlist = async () => {
    await click("Show gift ideas");
    await click("Like");
    await click("Review picks");
  };
  await shopper.goto(url);
  await click("Find a gift");
  await click("Mom loves gardening, under $60");
  await shortlist();
  await click("Select gift");
  await click("Simulated checkout");
  await click("Continue");
  await click("Continue");
  await shopper.getByLabel("Your message").fill("Have a great day!");
  await click("Continue");
  await click("Confirm simulated order");
  await shopper.getByText(/Temporary demo complete/).waitFor();
  console.log("temporary checkout passed");
  await click("Recipients");
  await click("Enable recipient memory");
  await expand("New recipient");
  await shopper.locator('input[name="name"]:visible').fill("Ava");
  await shopper.locator('input[name="relationship"]:visible').fill("mother");
  await click("Save");
  await click("Start gifting");
  await shopper
    .getByLabel("Gift request")
    .fill("Birthday gift. She loves gardening, under $60");
  await click("Send message");
  await shortlist();
  await expand("Help me decide");
  await click("Create invitation");
  const link = await shopper.getByLabel("Invitation link").inputValue();
  const requests = [],
    scripts = [];
  reviewer.on("request", (r) => requests.push(r.url()));
  reviewer.on("response", (r) => {
    if (r.request().resourceType() === "script") scripts.push(r.text());
  });
  const publicResponse = reviewer.waitForResponse((r) =>
    r.url().endsWith("/consult/open"),
  );
  await reviewer.goto(link);
  const response = await publicResponse;
  const data = await response.json();
  assert.equal(data.choices.length, 3);
  for (const p of data.choices)
    assert.deepEqual(Object.keys(p).sort(), ["description", "tile", "title"]);
  assert(
    !/price|budget|\$|Ava|session|score|synthetic:/i.test(JSON.stringify(data)),
  );
  assert.equal(response.headers()["cache-control"], "no-store");
  await reviewer.getByRole("radio").nth(1).check();
  await reviewer
    .getByLabel(/Why this one/)
    .fill("A cheerful choice for a sunny window!");
  await shot(reviewer, "consultation");
  assert(
    !requests.some(
      (r) =>
        r.includes("shop-") ||
        r.includes("products.json") ||
        r.includes(link.split("#")[1]),
    ),
  );
  for (const js of await Promise.all(scripts))
    assert(
      !/simulated_price_minor|synthetic:design-|"price":|\/api\/memory/.test(
        js,
      ),
    );
  for (const width of [360, 430, 768, 1280, 1440, 390]) {
    await reviewer.setViewportSize({ width, height: 880 });
    assert(
      await reviewer.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await click("Submit vote", reviewer);
  await reviewer.getByText("Vote recorded").waitFor();
  await click("Refresh votes");
  await shopper.getByText(/A cheerful choice/).waitFor();
  await click("Revoke invitation");
  await shopper.getByText("Revoked").waitFor();
  await reviewer.reload();
  await reviewer.getByText(/shopper revoked/).waitFor();
  console.log(
    "independent review, payload checks, voting and revocation passed",
  );
  await click("Save idea");
  await shopper.getByText("Saved to My Gifts").waitFor();
  await click("Select gift");
  await click("Simulated checkout");
  await click("Continue");
  await shopper.getByLabel(/Pickup/).check();
  await click("Continue");
  await shopper
    .getByLabel(/Personal line/)
    .fill("For your next garden project!");
  await click("Suggest a note");
  await click("Try another template");
  const note = shopper.getByLabel("Your message");
  assert((await note.inputValue()).includes("garden project"));
  await note.fill((await note.inputValue()) + " Enjoy!");
  await shopper
    .locator("#order")
    .evaluate((e) => e.parentElement.scrollIntoView());
  await shot(shopper, "note");
  await click("Continue");
  await shopper
    .locator("blockquote")
    .getByText(/Enjoy!/)
    .waitFor();
  await shopper
    .locator("#order")
    .evaluate((e) => e.parentElement.scrollIntoView());
  await shot(shopper, "checkout");
  await shopper.route(
    "**/checkout/confirm",
    async (route) => {
      assert(!route.request().postData().includes("garden project"));
      const sent = await route.fetch();
      assert.equal(sent.status(), 200);
      await route.abort();
    },
    { times: 1 },
  );
  await click("Confirm simulated order");
  await shopper.getByText(/Retry the same request/).waitFor();
  await click("Confirm simulated order");
  await shopper.getByText("Simulation complete").waitFor();
  await click("My Gifts");
  await shopper.getByText(/· planned ·/).waitFor();
  assert.equal(
    await shopper
      .locator("summary")
      .filter({ hasText: /· planned ·/ })
      .count(),
    1,
  );
  assert.equal(
    await shopper
      .locator("summary")
      .filter({ hasText: /Saved idea|· given ·/ })
      .count(),
    0,
  );
  assert.deepEqual(errors, []);
  console.log(
    "saved idea, generated and edited note, interrupted confirmation and one planned record passed",
  );
} finally {
  await browser.close();
  await site.close();
}
