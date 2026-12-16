import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const PUBLIC_PATHS = ["/login", "/pricing"];
for (const path of PUBLIC_PATHS) {
  test(`axe has no critical violations: ${path}`, async ({ page }) => {
    await page.goto(path);
    const results = await new AxeBuilder({ page }).analyze();
    const critical = results.violations.filter((violation) => violation.impact === "critical");
    expect(critical, `Critical accessibility violations on ${path}`).toEqual([]);
  });
}

test("unauthenticated dashboard access redirects to login", async ({ page }) => {
  await page.goto("/inbox");
  await expect(page).toHaveURL(/\/login$/);
});
