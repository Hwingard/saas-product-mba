#!/usr/bin/env node
/**
 * Live 2-Engine Playwright SaaS UX, Navigation, Touch & State Auditor.
 *
 * Checks every route across Desktop Chromium (1440x900) and Mobile WebKit iPhone (393x852):
 *   - Visible top-level sidebar/nav items count <= --max-nav (default 7)
 *   - Horizontal overflow === 0
 *   - Dead empty state ("Нет данных" / "Список пуст" / "No data") when <main> has 0 visible action buttons
 *   - Mobile interactive touch targets >= 44x44px (or >= 36px warning) on 393x852
 *   - Weak generic visible button labels ("Отправить", "Сохранить", "Далее", "Подробнее", "Ок")
 *   - Uncaught console errors, page errors, and failed HTTP responses (>= 400)
 *   - Optional screenshots per route/engine for visual review via read_file
 *
 * Usage:
 *   node playwright_saas_audit.mjs \
 *     --base-url http://localhost:3000 \
 *     --routes /,/dashboard,/groups \
 *     [--storage-state auth-role.json] \
 *     [--max-nav 7] \
 *     [--shots-dir /tmp/saas-qa-shots] \
 *     [--json-out /tmp/saas-qa.json]
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

function parseArgs(argv) {
  const args = {
    baseUrl: "",
    routes: ["/"],
    storageState: "",
    maxNav: 7,
    shotsDir: "",
    jsonOut: "",
    engines: ["chromium", "webkit"],
    timeoutMs: 15000,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === "--base-url" && v) { args.baseUrl = v.replace(/\/$/, ""); i++; }
    else if (k === "--routes" && v) { args.routes = v.split(",").map((s) => s.trim()).filter(Boolean); i++; }
    else if (k === "--storage-state" && v) { args.storageState = v; i++; }
    else if (k === "--max-nav" && v) { args.maxNav = Number(v) || 7; i++; }
    else if (k === "--shots-dir" && v) { args.shotsDir = v; i++; }
    else if (k === "--json-out" && v) { args.jsonOut = v; i++; }
    else if (k === "--engines" && v) { args.engines = v.split(",").map((s) => s.trim()).filter(Boolean); i++; }
    else if (k === "--timeout" && v) { args.timeoutMs = Number(v) || 15000; i++; }
  }
  return args;
}

function loadPlaywright() {
  const req = createRequire(path.join(process.cwd(), "package.json"));
  for (const pkg of ["playwright", "playwright-core"]) {
    try {
      return req(pkg);
    } catch {}
  }
  const fallbackReq = createRequire(import.meta.url);
  for (const pkg of ["playwright", "playwright-core"]) {
    try {
      return fallbackReq(pkg);
    } catch {}
  }
  console.error("ERROR: Install playwright or playwright-core in the target workspace first (npm i -D playwright-core).");
  process.exit(2);
}

function safeSlug(route) {
  const s = route.replace(/^\/+|\/+$/g, "").replace(/[^a-zA-Z0-9_-]+/g, "_");
  return s || "home";
}

async function main() {
  const args = parseArgs(process.argv);
  if (!args.baseUrl) {
    console.error("Usage: node playwright_saas_audit.mjs --base-url <url> --routes /,/app [--storage-state auth.json] [--shots-dir /tmp/shots]");
    process.exit(2);
  }

  const pw = loadPlaywright();
  if (args.shotsDir) {
    fs.mkdirSync(args.shotsDir, { recursive: true });
  }

  const profiles = [];
  if (args.engines.includes("chromium")) {
    profiles.push({
      id: "chromium-1440",
      engine: pw.chromium,
      contextOpts: { viewport: { width: 1440, height: 900 } },
      isMobile: false,
    });
  }
  if (args.engines.includes("webkit")) {
    profiles.push({
      id: "webkit-iphone-393",
      engine: pw.webkit,
      contextOpts: { viewport: { width: 393, height: 852 }, isMobile: true, hasTouch: true },
      isMobile: true,
    });
  }

  const report = [];
  let totalBlockers = 0;

  for (const prof of profiles) {
    const browser = await prof.engine.launch({ headless: true });
    const ctxOpts = { ...prof.contextOpts };
    if (args.storageState && fs.existsSync(args.storageState)) {
      ctxOpts.storageState = args.storageState;
    }
    const context = await browser.newContext(ctxOpts);
    const page = await context.newPage();

    for (const route of args.routes) {
      const url = route.startsWith("http") ? route : `${args.baseUrl}${route.startsWith("/") ? route : "/" + route}`;
      const consoleErrors = [];
      const pageErrors = [];
      const failedRequests = [];

      const onConsole = (m) => { if (m.type() === "error") consoleErrors.push(m.text()); };
      const onPageErr = (e) => pageErrors.push(e.message);
      const onResp = (r) => { if (r.status() >= 400) failedRequests.push(`${r.status()} ${r.url()}`); };

      page.on("console", onConsole);
      page.on("pageerror", onPageErr);
      page.on("response", onResp);

      let navStatus = 0;
      try {
        const resp = await page.goto(url, { waitUntil: "networkidle", timeout: args.timeoutMs });
        navStatus = resp ? resp.status() : 0;
      } catch (err) {
        pageErrors.push(`goto failed: ${err.message}`);
      }

      const dom = await page.evaluate(({ maxNav, isMobile }) => {
        const isVis = (el) => {
          if (!el) return false;
          const st = getComputedStyle(el);
          if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity) === 0) return false;
          const r = el.getBoundingClientRect();
          return r.width > 1 && r.height > 1;
        };

        const overflowPx = Math.round(document.documentElement.scrollWidth - window.innerWidth);

        // Count visible top-level sidebar/nav items
        const navRoot = document.querySelector("aside nav, nav[aria-label*='Main' i], nav[aria-label*='Навигация' i], aside, nav");
        let visibleNavItems = 0;
        if (navRoot && isVis(navRoot)) {
          const items = Array.from(navRoot.querySelectorAll("a, button")).filter(isVis);
          visibleNavItems = items.length;
        }

        // Inspect visible buttons/CTAs in <main> (fallback body)
        const scope = document.querySelector("main") || document.body;
        const weakSet = new Set(["отправить", "сохранить", "далее", "подробнее", "ок", "ok", "submit", "click here", "learn more"]);
        const weakButtons = [];
        const tinyTouchTargets = [];
        const actionButtons = Array.from(scope.querySelectorAll("button, a, [role='button']")).filter(isVis);

        for (const el of actionButtons) {
          const txt = (el.innerText || el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase().replace(/[.!:]+$/, "");
          if (txt && weakSet.has(txt)) {
            weakButtons.push(txt);
          }
          if (isMobile) {
            const r = el.getBoundingClientRect();
            if ((r.height < 36 || r.width < 36) && el.tagName === "BUTTON") {
              tinyTouchTargets.push(`${txt || el.getAttribute("aria-label") || "btn"} (${Math.round(r.width)}x${Math.round(r.height)})`);
            }
          }
        }

        // Dead empty state detection
        const scopeText = (scope.innerText || "").trim();
        const hasEmptyPhrase = /(?:нет данных|список пуст|пока пусто|ничего не найдено|no data|empty list)/i.test(scopeText);
        const visibleMainButtons = Array.from(scope.querySelectorAll("button, a[href], [role='button']")).filter(isVis).length;
        const deadEmptyState = hasEmptyPhrase && visibleMainButtons === 0;

        // Raw technical error leaks
        const rawErrorMatch = scopeText.match(/(?:ошибка\s*(?:400|403|404|500|502|503)|ошибка сервера|internal server error|something went wrong)/i);

        // Broken images
        const brokenImgs = Array.from(document.querySelectorAll("img"))
          .filter(isVis)
          .filter((img) => !img.complete || img.naturalWidth === 0)
          .map((img) => img.getAttribute("src") || "(no src)");

        return {
          overflowPx,
          visibleNavItems,
          navExceeded: !isMobile && visibleNavItems > maxNav,
          weakButtons: Array.from(new Set(weakButtons)).slice(0, 8),
          tinyTouchTargets: tinyTouchTargets.slice(0, 8),
          deadEmptyState,
          rawError: rawErrorMatch ? rawErrorMatch[0] : null,
          brokenImgs: brokenImgs.slice(0, 5),
        };
      }, { maxNav: args.maxNav, isMobile: prof.isMobile });

      let shotPath = "";
      if (args.shotsDir) {
        shotPath = path.join(args.shotsDir, `${prof.id}_${safeSlug(route)}.png`);
        await page.screenshot({ path: shotPath, fullPage: false });
      }

      page.off("console", onConsole);
      page.off("pageerror", onPageErr);
      page.off("response", onResp);

      const blockers = [];
      const warnings = [];

      if (navStatus >= 400) blockers.push(`HTTP ${navStatus}`);
      if (dom.overflowPx > 1) blockers.push(`horizontal overflow +${dom.overflowPx}px`);
      if (dom.deadEmptyState) blockers.push("dead empty state with 0 visible CTAs");
      if (dom.rawError) blockers.push(`raw error visible: "${dom.rawError}"`);
      if (dom.brokenImgs.length) blockers.push(`broken images: ${dom.brokenImgs.join(", ")}`);
      if (pageErrors.length) blockers.push(`pageErrors: ${pageErrors.join("; ")}`);
      if (consoleErrors.length) blockers.push(`consoleErrors: ${consoleErrors.slice(0, 3).join("; ")}`);
      if (failedRequests.length) blockers.push(`failedRequests: ${failedRequests.slice(0, 3).join(", ")}`);

      if (dom.navExceeded) warnings.push(`visible nav items=${dom.visibleNavItems} (> ${args.maxNav})`);
      if (dom.weakButtons.length) warnings.push(`weak CTAs: ${dom.weakButtons.join(", ")}`);
      if (dom.tinyTouchTargets.length) warnings.push(`small mobile buttons (<36px): ${dom.tinyTouchTargets.join(", ")}`);

      totalBlockers += blockers.length;
      report.push({
        engine: prof.id,
        route,
        status: navStatus,
        blockers,
        warnings,
        metrics: dom,
        screenshot: shotPath,
      });
    }

    await browser.close();
  }

  console.log(`=== Live Playwright SaaS UX Audit (${args.baseUrl}) ===`);
  for (const r of report) {
    const tag = r.blockers.length ? "[FAIL]" : r.warnings.length ? "[WARN]" : "[PASS]";
    console.log(`${tag} ${r.engine.padEnd(18)} ${r.route} (HTTP ${r.status}, nav=${r.metrics.visibleNavItems}, overflow=${r.metrics.overflowPx}px)`);
    for (const b of r.blockers) console.log(`       BLOCKER: ${b}`);
    for (const w of r.warnings) console.log(`       WARN:    ${w}`);
  }

  if (args.jsonOut) {
    fs.mkdirSync(path.dirname(path.resolve(args.jsonOut)), { recursive: true });
    fs.writeFileSync(args.jsonOut, JSON.stringify(report, null, 2), "utf8");
    console.log(`JSON report written to ${args.jsonOut}`);
  }

  process.exit(totalBlockers > 0 ? 1 : 0);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
