import { expect, test } from "@playwright/test";

const PUBLIC_PATHS = ["/", "/features", "/pricing", "/contact", "/privacy", "/terms"];

for (const path of PUBLIC_PATHS) {
  test(`public page loads with 200: ${path}`, async ({ page }) => {
    const response = await page.goto(path);
    expect(response?.status(), `${path} response status`).toBeLessThan(400);
    await expect(page.locator("body")).toBeVisible();
    await expect(page.getByRole("heading").first()).toBeVisible();
  });
}

test("pricing page shows the three published plans", async ({ page }) => {
  await page.goto("/pricing");
  const plans = page.locator("article.pricing-card");
  await expect(plans).toHaveCount(3);
  for (const plan of ["Starter", "Pro", "Enterprise"]) {
    await expect(plans.getByRole("heading", { name: plan })).toBeVisible();
  }
  const ctaCount = await page.getByRole("button", { name: /start|upgrade|contact|choose|get started/i }).count();
  expect(ctaCount + await page.getByRole("link", { name: /start|upgrade|contact|choose|get started/i }).count()).toBeGreaterThan(0);
});

test("login email input matches password input width", async ({ page }) => {
  await page.goto("/login");
  const email = page.getByPlaceholder("you@company.com");
  const password = page.getByPlaceholder("Enter your password");
  const emailBox = await email.boundingBox();
  const passwordBox = await password.boundingBox();
  expect(emailBox).not.toBeNull();
  expect(passwordBox).not.toBeNull();
  expect(Math.abs((emailBox?.width ?? 0) - (passwordBox?.width ?? 0))).toBeLessThan(1);
});

test("signup form renders required account fields", async ({ page }) => {
  await page.goto("/signup");
  await expect(page.getByLabel(/name|full name/i).or(page.getByPlaceholder(/name|full name/i)).first()).toBeVisible();
  await expect(page.getByLabel(/email/i).or(page.getByPlaceholder(/email/i)).first()).toBeVisible();
  await expect(page.getByLabel(/password/i).or(page.getByPlaceholder(/password/i)).first()).toBeVisible();
  await expect(page.getByLabel(/organization|company|workspace/i).or(page.getByPlaceholder(/organization|company|workspace/i)).first()).toBeVisible();
});
