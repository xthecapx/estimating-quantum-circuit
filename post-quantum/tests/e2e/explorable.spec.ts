import { expect, test } from "@playwright/test";

test.describe("Post-quantum interactive light companion", () => {
  test("renders updated manuscript title, zero box overflows, and all interactive Ch. 0–6 flows @narrow", async ({
    page,
    request,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (err) => errors.push(err.message));

    await page.goto("./");

    // Updated paper title from main.tex
    await expect(
      page.getByRole("heading", {
        level: 1,
        name: /Measuring the scalability of cryptanalytic algorithm components for risk assessment/i,
      }),
    ).toBeVisible();

    // Bundled manuscript PDF is reachable (HTTP 200)
    const pdfRes = await request.get("./paper/quantum-security-ground-truth.pdf");
    expect(pdfRes.status()).toBe(200);

    // Initial top load starts cleanly at 0% progress
    await expect(page.locator(".rail-foot")).toHaveText("0%");

    // Paper-to-Interactive map cards visible in Ch. 0
    await expect(page.locator(".map-card")).toHaveCount(6);

    // Chapter 0: Interactive author anchors + floating popover card (zero hero layout shift!)
    const heroLead = page.locator(".hero-lead");
    const leadYBefore = (await heroLead.boundingBox())!.y;
    await page.getByRole("link", { name: /Daniel Sierra-Sosa/i }).click();
    await expect(page.getByRole("link", { name: /sierrasosa@cua\.edu/i })).toBeVisible();
    await expect(page.getByRole("link", { name: /ORCID 0000-0003-1326-0867/i })).toBeVisible();
    expect(Math.abs((await heroLead.boundingBox())!.y - leadYBefore)).toBeLessThanOrEqual(1);
    await page.getByRole("link", { name: /Cristian Marquez/i }).click();
    await expect(page.getByRole("link", { name: /c\.marquezb@uniandes\.edu\.co/i })).toBeVisible();
    await expect(page.getByRole("link", { name: /0009-0003-2708-0469/i })).toBeVisible();
    await page.locator(".author-close").click();

    // Chapter 0: Cite Us interactive citation modal (BibTeX / APA 7 / IEEE / Plain + GitHub PDF URL)
    await page.locator("#ch0").getByRole("button", { name: /Cite Us/i }).click();
    const citeDialog = page.getByRole("dialog");
    await expect(citeDialog).toBeVisible();
    const citeBox = citeDialog.locator("textarea.cite-box");
    await expect(citeBox).toHaveValue(/@unpublished\{sierrasosa2026scalability/);
    await expect(citeBox).toHaveValue(
      /https:\/\/github\.com\/xthecapx\/estimating-quantum-circuit\/blob\/main\/papers\/quantum-security-ground-truth\/main\.pdf/,
    );
    await citeDialog.getByRole("tab", { name: "APA 7" }).click();
    await expect(citeBox).toHaveValue(/Garcés, K\., & Marquez, C\. \(2026\)/);
    await citeDialog.getByRole("tab", { name: "IEEE" }).click();
    await expect(citeBox).toHaveValue(/D\. Sierra-Sosa, J\. G\. Lalinde-Pulido, K\. Garcés, and C\. Marquez/);
    await citeDialog.getByRole("tab", { name: "Plain" }).click();
    await expect(citeBox).toHaveValue(/PDF: https:\/\/github\.com\/xthecapx/);
    await citeDialog.locator(".cite-close").click();
    await expect(citeDialog).toBeHidden();

    // Chapter 0: Two Traps balance slider (left panic, center balanced, right complacency) + Myth check
    const trapSlider = page.locator("input.trap-range");
    await expect(trapSlider).toBeVisible();
    await expect(page.locator(".trap-stage")).toHaveAttribute("data-trap", "balanced");
    await trapSlider.fill("0");
    await expect(page.locator(".trap-stage")).toHaveAttribute("data-trap", "panic");
    await expect(page.locator("#ch0").getByText("9.0%")).toBeVisible();
    await trapSlider.fill("2");
    await expect(page.locator(".trap-stage")).toHaveAttribute("data-trap", "complacency");
    await expect(page.getByText("Record Now")).toBeVisible();
    await page.getByRole("button", { name: "Misleading" }).first().click();
    await expect(page.getByText(/1 \/ 4 claims tested/i)).toBeVisible();
    await page.getByRole("button", { name: /Flip back/i }).first().click();
    await expect(page.getByText(/0 \/ 4 claims tested/i)).toBeVisible();

    // Chapter 1: Unified bottom-right FAB (Next -> Play -> Finish -> Replay) + ZERO vertical layout jump!
    const ch1 = page.locator("#ch1");
    const fab = ch1.locator(".sim-fab");
    await ch1.scrollIntoViewIfNeeded();
    await expect(fab).toBeVisible();

    const getCanvasDocTop = () =>
      page.evaluate(() => {
        const el = document.querySelector("#ch1 .canvas-stage")!;
        return Math.round(el.getBoundingClientRect().top + window.scrollY);
      });
    const isDesktop = (page.viewportSize()?.width ?? 1280) >= 900;
    const initialDocTop = await getCanvasDocTop();

    // Verify Play actually advances animation frames
    await fab.getByRole("button", { name: /Play/i }).click();
    await expect(fab.getByRole("button", { name: /Pause/i })).toBeVisible();
    await page.waitForTimeout(350);
    await fab.getByRole("button", { name: /Pause/i }).click();

    // Step across all phases and verify canvas document Y never jumps on desktop (0px layout shift!)
    await fab.getByRole("button", { name: /Next/i }).click();
    await expect(ch1.getByText(/Step 2 \/ 9/i)).toBeVisible();
    if (isDesktop) expect(Math.abs((await getCanvasDocTop()) - initialDocTop)).toBeLessThanOrEqual(1);

    await ch1.getByRole("tab", { name: /2\. M1–M8 Map/i }).click();
    await expect(ch1.locator(".fade-layer.visible .mod-pill")).toHaveCount(8);
    if (isDesktop) expect(Math.abs((await getCanvasDocTop()) - initialDocTop)).toBeLessThanOrEqual(1);

    await fab.getByRole("button", { name: /See Threats/i }).click();
    await expect(ch1.getByText(/Inside a Wrapped Backup/i)).toBeVisible();
    if (isDesktop) expect(Math.abs((await getCanvasDocTop()) - initialDocTop)).toBeLessThanOrEqual(1);

    // Advance to final Step 9 (PQC Shields active) and confirm Next becomes Replay
    await fab.getByRole("button", { name: /Next/i }).click(); // Step 7 Shor
    await fab.getByRole("button", { name: /Next/i }).click(); // Step 8 Grover
    await fab.getByRole("button", { name: /Enable PQC/i }).click(); // Step 9 PQC Shields
    await expect(ch1.getByText(/new wrapper protects future backups/i)).toBeVisible();
    if (isDesktop) expect(Math.abs((await getCanvasDocTop()) - initialDocTop)).toBeLessThanOrEqual(1);
    await expect(fab.getByRole("button", { name: /Replay/i })).toBeVisible();

    // Click Replay -> resets to Step 1 and starts playing
    await fab.getByRole("button", { name: /Replay/i }).click();
    await expect(ch1.getByText(/Step 1 \/ 9/i)).toBeVisible();
    await expect(fab.getByRole("button", { name: /Pause/i })).toBeVisible();
    await fab.getByRole("button", { name: /Pause/i }).click();
    await ch1.getByRole("tab", { name: /3\. Quantum Threats/i }).click();

    // Assert zero SVG station-box overflows in Chapter 1
    const stationOverflows = await page.evaluate(() => {
      const issues: string[] = [];
      document.querySelectorAll("#ch1 .station-node").forEach((g) => {
        const rect = g.querySelector("rect.station-box");
        if (!rect) return;
        const rBox = rect.getBoundingClientRect();
        g.querySelectorAll("text").forEach((txt) => {
          const tBox = txt.getBoundingClientRect();
          if (tBox.right > rBox.right + 1.5 || tBox.left < rBox.left - 1.5) {
            issues.push(`${txt.textContent?.trim()} overflow`);
          }
        });
      });
      return issues;
    });
    expect(stationOverflows).toEqual([]);

    // Chapter 2: Gate-depth race + Reset + 100-dot guessing floor + ECharts explorer
    await page.getByRole("button", { name: /Show results/i }).click();
    await expect(page.locator(".lane-card[aria-pressed=true]")).toHaveCount(0);
    await expect(page.getByText(/81\.8% measured success/i)).toBeVisible();
    await page.locator("#ch2").getByRole("button", { name: /Reset/i }).click();
    await page.locator(".lane-card").first().click();
    await page.getByRole("button", { name: /Show results/i }).click();
    await expect(page.getByText("You picked the highest score.", { exact: true })).toBeVisible();
    await page.getByRole("button", { name: /Remove the guessing baseline/i }).click();
    await expect(page.getByText(/83\.9% Chance-Corrected/i)).toBeVisible();
    await page.getByRole("button", { name: /Across Providers/i }).click();
    await expect(page.getByText(/IonQ Forte-1 ran 1 exploratory/i)).toBeVisible();

    // Chapter 3: Shor N=15 blindfold range + Kingston switches
    await page.getByRole("button", { name: /a = 7/i }).click();
    await expect(page.getByText(/No clear advantage over guessing/i)).toBeVisible();

    const ch3 = page.locator("#ch3");
    await ch3.getByText("How to read the signal").click();
    await ch3.getByRole("button", { name: /See this calculation/ }).click();
    await expect(page.locator("#ch6 .btn-chip.active")).toContainText("IBM Fez · a=7, M=3");
    await ch3.getByRole("button", { name: "IBM Kingston", exact: true }).first().click();
    await expect(ch3.locator(".finding")).toContainText("scored below guessing");
    const switches = ch3.locator("button.toggle-switch");
    await switches.nth(0).click();
    await switches.nth(1).click();
    await expect(ch3.locator(".readout-val")).toContainText("+72.1%");

    // Chapter 4: compare time scales and inspect the studies in Table 5.
    const ch4 = page.locator("#ch4");
    await ch4.getByRole("button", { name: /Full scale/ }).click();
    await expect(ch4.locator(".queue-marker")).toContainText("526.4 s");
    await ch4.getByRole("button", { name: /Zoom to 4\.92 s/ }).click();
    await expect(ch4.getByText(/three timings overlap/)).toBeVisible();
    await ch4.getByRole("button", { name: /Expand all/i }).click();
    await expect(ch4.getByText("How it worked")).toHaveCount(9);

    // Chapter 5: Interactive mini M1-M8 chips + Preview brief + Defenses close overlap
    const ch5 = page.locator("#ch5");
    await expect(ch5.getByText(/10 yr of overlap/i)).toBeVisible();
    await ch5.locator(".mini-m-chip").first().click(); // Activates M1 hybrid TLS
    const checkboxes = ch5.locator(".defense-item input[type='checkbox']");
    expect(await checkboxes.nth(0).isChecked()).toBe(true);
    await checkboxes.nth(1).check();
    const horizon = ch5.getByRole("slider").last();
    await horizon.fill("12");
    await expect(ch5.locator(".verdict-title")).toContainText("1 yr of overlap");
    await expect(ch5.locator(".verdict-nums")).toContainText("Plan 13");
    await horizon.fill("15");
    for (let i = 2; i < 4; i++) {
      await checkboxes.nth(i).check();
    }
    await expect(ch5.getByText(/No overlap in this scenario/i)).toBeVisible();
    await ch5.getByRole("button", { name: /Preview brief/i }).click();
    await expect(ch5.locator("textarea.brief-preview")).toBeVisible();

    // Chapter 6: Provenance drawer
    await page.getByText("What data support the study?").click();
    await page.getByText(/Check the source files/).click();
    await expect(page.getByText(/experiments\/dataset_out\/dataset_manifest\.json/i)).toBeVisible();

    // Slim left spine rail + 7 full-width sticky push chapter headers
    await expect(page.locator(".rail-seg")).toHaveCount(7);
    await expect(page.locator(".chapter-sticky-bar")).toHaveCount(7);

    // Sticky bar spans full width to the right edge of the viewport
    const stickyMetrics = await page.evaluate(() => {
      const bar = document.querySelector(".chapter-sticky-bar")!.getBoundingClientRect();
      return { right: Math.round(bar.right), viewportWidth: window.innerWidth };
    });
    expect(Math.abs(stickyMetrics.right - stickyMetrics.viewportWidth)).toBeLessThanOrEqual(2);

    // Sticky push contact test: scrolling until ch1 is 20px from top pushes ch0 flush with 0px gap!
    const pushGap = await page.evaluate(() => {
      const ch1 = document.getElementById("ch1")!;
      const ch1DocTop = ch1.getBoundingClientRect().top + window.scrollY;
      window.scrollTo({ top: ch1DocTop - 20, behavior: "instant" });
      const bar0 = document.querySelector("#ch0 .chapter-sticky-bar")!.getBoundingClientRect();
      const bar1 = document.querySelector("#ch1 .chapter-sticky-bar")!.getBoundingClientRect();
      return Math.round(bar1.top - bar0.bottom);
    });
    expect(Math.abs(pushGap)).toBeLessThanOrEqual(1);

    // Scrolling to bottom sets progress to 100% and fills last section (06) to 100%
    await page.evaluate(() =>
      window.scrollTo({ top: document.documentElement.scrollHeight, behavior: "instant" }),
    );
    await page.waitForTimeout(120);
    await expect(page.locator(".rail-foot")).toHaveText("100%");
    await expect(page.locator(".rail-seg").last()).toHaveClass(/current/);
    await expect(page.locator(".rail-seg .seg-fill").last()).toHaveAttribute("style", /height:\s*100%/);

    // Bilingual EN -> ES toggle via slim left rail icon button + Spanish Chapter 1 zero overflow check
    await page.locator(".rail-icon-btn.lang").click();
    await expect(page.getByText(/Cómo conecta esta guía interactiva con el artículo/i)).toBeVisible();
    await expect(page.getByText(/Dos errores opuestos al evaluar el riesgo cuántico/i)).toBeVisible();
    expect(page.url()).toContain("lang=es");

    const esOverflows = await page.evaluate(() => {
      const issues: string[] = [];
      document.querySelectorAll("#ch1 .station-node").forEach((g) => {
        const rect = g.querySelector("rect.station-box");
        if (!rect) return;
        const rBox = rect.getBoundingClientRect();
        g.querySelectorAll("text").forEach((txt) => {
          const tBox = txt.getBoundingClientRect();
          if (tBox.right > rBox.right + 1.5 || tBox.left < rBox.left - 1.5) {
            issues.push(`${txt.textContent?.trim()} overflow`);
          }
        });
      });
      return issues;
    });
    expect(esOverflows).toEqual([]);

    expect(errors).toEqual([]);
  });

  test("Play FAB animates live packets and advances steps even with reduced-motion enabled", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("./");

    const ch1 = page.locator("#ch1");
    const fab = ch1.locator(".sim-fab");
    await fab.getByRole("button", { name: /Play/i }).click();

    const pkt = ch1.locator(".live-packet").first();
    const box1 = await pkt.boundingBox();
    await page.waitForTimeout(450);
    const box2 = await pkt.boundingBox();

    expect(box1).not.toBeNull();
    expect(box2).not.toBeNull();
    const moved = Math.hypot((box2!.x - box1!.x), (box2!.y - box1!.y));
    expect(moved).toBeGreaterThan(2);
  });
});

test("map follows each station and language reflows at phone width @narrow", async ({page}) => {
  await page.goto("./");
  await expect(page.locator("#ch1 .comm-svg")).toBeVisible();
  await page.setViewportSize({width:390, height:844});
  const selected = page.locator("#ch1 .station-node.selected");
  for (const name of ["Session Gatekeeper", "Live Database", "15-Year Backup Locker"]) {
    await page.locator("#ch1 .fab-primary").click();
    await expect(selected).toHaveAttribute("aria-label", name);
    await expect.poll(() => selected.evaluate(el => {
      const node = el.getBoundingClientRect();
      const box = el.closest(".svg-wrap")!.getBoundingClientRect();
      return node.left >= box.left && node.right <= box.right;
    })).toBe(true);
  }
  const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  await expect.poll(overflow).toBe(0);
  await page.locator(".rail-icon-btn.lang").click();
  await expect(page.locator("#ch5 .verdict-title")).toContainText("solapamiento");
  await expect.poll(overflow).toBe(0);
  await page.setViewportSize({width:320,height:640});
  await expect.poll(overflow).toBe(0);
});

test("Shor example, guide and chart share one selection @narrow", async ({ page }) => {
  await page.goto("./#ch3");
  const lab = page.locator("#ch3");
  const pick = (name: string) => lab.getByRole("button", { name, exact: true });
  await pick("M = 2").click();
  await lab.getByRole("button", { name: /a = 7/ }).click();
  await expect(lab.locator(".precision")).toContainText("3 counting + 4 work = 7 qubits");
  await expect(lab.locator(".cycle button")).toHaveText(["1", "7", "4", "13", "1"]);
  await pick("Step 2 · 4").click();
  await expect(lab.locator(".worked")).toContainText("7 × 7 mod 15 = 4");
  await pick("M = 6").click();
  await lab.getByRole("button", { name: /How Shor works/ }).click();
  const guide = page.getByRole("dialog");
  await expect(guide).toContainText("16/64 = 1/4");
  await expect(guide).toContainText("3 × 5 = 15");
  await expect(guide.locator("li")).toHaveCount(4);
  await page.keyboard.press("Escape");
  await expect(guide).toBeHidden();
  await pick("Mean · Fig. 3a").click();
  // Select the second green marker (base 4, M = 3) directly in the SVG plot.
  const markers = lab.locator('.plot-grid svg path[transform][fill="#009E73" i]');
  await expect(markers).toHaveCount(5);
  await markers.nth(1).click();
  await expect(lab.locator(".cycle button")).toHaveText(["1", "4", "1"]);
  await expect(pick("M = 3")).toHaveAttribute("aria-pressed", "true");
  await expect(lab.locator(".finding")).toContainText("Mean across 3 chips");
  await expect(lab.locator(".signal")).toHaveText("+33.6%");
  await page.locator(".rail-icon-btn.lang").click();
  await lab.getByRole("button", { name: /Cómo funciona Shor/ }).click();
  await expect(guide).toContainText("4/8 = 1/2");
  await expect(guide).toContainText("Cuántico");
  await guide.getByRole("button", { name: "Cerrar" }).click();
  expect(await lab.evaluate(el => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(1);
});

test("Kingston settings compare all four recorded means and disclose job ranges @narrow", async ({ page }) => {
  await page.goto("./#ch3");
  const panel = page.locator("#ch3 .settings");
  const toggles = panel.locator(".toggle-switch");
  const values = ["-1.2%", "+43.8%", "+69.3%", "+72.1%"];
  await expect(panel.locator("table")).toBeHidden();
  for (const [index, mean] of values.entries()) {
    const column = panel.locator(".column").nth(index);
    await column.focus();
    await page.keyboard.press("Enter");
    await expect(column).toHaveAttribute("aria-pressed", "true");
    await expect(panel.locator(".readout-val")).toHaveText(mean);
    await expect(toggles.first()).toHaveAttribute("aria-pressed", String(index < 2));
    await expect(toggles.last()).toHaveAttribute("aria-pressed", String(index % 2 === 0));
  }
  await panel.locator("summary").click();
  await expect(panel.locator("tbody tr")).toHaveCount(4);
  await expect(panel.locator("tbody tr").first()).toContainText("-4.3% – 2.0%");
  await expect(panel.locator("tbody tr.current")).toContainText("66.0% – 78.1%");
  await page.locator(".rail-icon-btn.lang").click();
  await expect(panel.locator(".readout-val")).toContainText("72,1");
  await expect(panel.locator("summary")).toContainText("cómo leer los rangos");
  expect(await panel.evaluate(el => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(1);
});
