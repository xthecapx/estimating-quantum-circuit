import { expect, test } from "@playwright/test";

test("Table 4 keeps queue, processor time and Braket elapsed time distinct @narrow", async ({ page }) => {
  await page.goto("./#ch4");
  const section = page.getByRole("region", { name: /Where did nine minutes go/ });
  await expect(page.locator("#ch4 h2")).toBeInViewport();
  await expect(section.locator(".queue")).toContainText("2,693 jobs");
  await expect(section.locator(".breakdown")).toContainText("2,289 jobs");
  await expect(section.locator(".measure b")).toHaveText(["4.92 s", "1.972 s", "0.270 s"]);
  const circuit = section.locator(".track div").last();
  const fraction = () => circuit.evaluate(el => parseFloat((el as HTMLElement).style.width));
  expect(await fraction()).toBeCloseTo(100 * 0.270 / 4.92, 3);
  await section.getByRole("button", { name: /Full scale/ }).click();
  expect(await fraction()).toBeCloseTo(100 * 0.270 / 540, 3);
  await section.locator("summary").click();
  const cohorts = section.locator(".cohorts div");
  await expect(cohorts).toHaveCount(4);
  await expect(cohorts.nth(0)).toContainText("4,582.0 s total");
  await expect(cohorts.nth(1)).toContainText("816 s total");
  await expect(cohorts.nth(2)).toContainText("Median elapsed time · 209.2 s");
  await expect(cohorts.nth(3)).toContainText("Median elapsed time · 433.0 s");
  await page.locator(".rail-icon-btn.lang").click();
  await expect(page.locator("#ch4 .measure b")).toHaveText(["4,92 s", "1,972 s", "0,270 s"]);
});

test("Table 5 combines filters, bilingual search and keyboard disclosures @narrow", async ({ page }) => {
  await page.goto("./#ch4");
  const chapter = page.locator("#ch4");
  await chapter.getByRole("link", { name: /Nine studies/ }).click();
  await expect(chapter.locator("#table-5")).toBeFocused();
  const search = chapter.getByRole("searchbox");
  const questions = chapter.locator(".question");
  const answers = chapter.locator(".answer:visible");
  await expect(questions).toHaveCount(9);
  await expect(answers).toHaveCount(1);
  await chapter.getByRole("button", { name: "Shor 2" }).click();
  await expect(questions).toHaveCount(2);
  await chapter.getByRole("button", { name: "Expand all" }).click();
  await expect(answers).toHaveCount(2);
  await chapter.getByRole("button", { name: "Collapse all" }).click();
  await expect(answers).toHaveCount(0);
  await questions.last().focus();
  await page.keyboard.press("Enter");
  await expect(answers).toContainText("calculated its order");
  await search.fill("baumer");
  await expect(chapter.getByText(/No studies match/)).toBeVisible();
  await chapter.getByRole("button", { name: "Clear filters" }).click();
  await expect(search).toHaveValue("");
  await expect(questions).toHaveCount(9);
  await search.fill("voting ionq");
  await expect(questions).toHaveCount(1);
  await expect(questions).toContainText("Chen et al.");
  await expect(answers.getByRole("link")).toHaveAttribute("href", /10\.22331/);
  await page.locator(".rail-icon-btn.lang").click();
  await expect(questions).toContainText("Estimación de fase");
  await expect(answers).toContainText("Cómo lo lograron");
  await search.fill("100 cubits");
  await expect(questions).toContainText("Coote et al.");
});

test("Table 6 links selected qubit ranges and bounds to the right interpretation @narrow", async ({ page }) => {
  await page.goto("./#ch4");
  const chapter = page.locator("#ch4");
  await expect(chapter.locator(".heading a")).toHaveCount(3);
  for (const [i, num] of [10, 11, 15].entries()) {
    await expect(chapter.locator(".heading a").nth(i)).toHaveAttribute("href", "./paper/quantum-security-ground-truth.pdf#page=" + num);
  }
  const plot = chapter.locator(".plot");
  const reading = chapter.locator("#scale-reading");
  await expect(plot.locator("button")).toHaveCount(6);
  await expect(reading).toContainText("1,450 logical qubits");
  await plot.getByRole("button", { name: /surface code/ }).click();
  await expect(reading.locator(".value")).toHaveText("<1,000,000");
  await expect(reading).toContainText("upper bound");
  await chapter.getByRole("button", { name: "Our circuits" }).click();
  await expect(plot.locator("button")).toHaveCount(3);
  await expect(plot.locator(".axis span").last()).toHaveText("12");
  await plot.getByRole("button", { name: /Shor/ }).click();
  await expect(reading).toContainText("−3.6% to +4.4%");
  await chapter.getByRole("button", { name: "Up to ECC-256" }).click();
  await expect(plot.locator("button")).toHaveCount(4);
  await expect(reading).toContainText("26 days");
  await chapter.getByRole("button", { name: "All rows" }).click();
  await plot.getByRole("button", { name: /qLDPC/ }).click();
  await page.locator(".rail-icon-btn.lang").click();
  await expect(reading).toContainText("≈100.000");
  await expect(reading).toContainText("Pinnacle");
  await page.setViewportSize({ width: 320, height: 640 });
  await expect(chapter.locator(".axis span").last()).toHaveText("1M");
  for (const selector of [".axis span", ".milestones li > span"]) {
    const wrapped = await chapter.locator(selector).evaluateAll(items =>
      items.filter(el => el.getBoundingClientRect().height > parseFloat(getComputedStyle(el).lineHeight) + 1)
        .map(el => el.textContent));
    expect(wrapped).toEqual([]);
  }
  expect(await chapter.evaluate(el => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(1);
});
