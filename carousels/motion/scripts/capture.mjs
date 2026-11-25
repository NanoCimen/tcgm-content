// Real screenshots of the live public site at phone size, for the motion reels.
// Adapted from video-shotcraft's assets/scripts/capture-template.mjs (Apache-2.0): the screen at 3x, element cutouts,
// the same screen with the cut-out elements hidden (so they can animate in over it), and a layout.json of boxes.
// Public pages only, signed out: no login, no account data.
//
//   node scripts/capture.mjs
import puppeteer from "puppeteer-core";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, "..", "public", "live");
const BASE = "https://tcgm-beige.vercel.app";
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const VIEWPORT = { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true };

// cutouts: [name, predicate source run on every candidate element, pick ("all" | "smallest"), hide on the -empty shot]
const PAGES = [
  { name: "market", path: "/collection/pokemon",
    cutouts: [["row", `e => e.matches("a, button") && /Comprar/.test(e.innerText) && e.getBoundingClientRect().height > 80`, "all", true]] },
  { name: "register", path: "/?auth=register",
    cutouts: [["dialog", `e => e.tagName === "DIV" && /Registrar/.test(e.innerText) && /Continuar/.test(e.innerText)`, "smallest", true]] },
  { name: "dashboard", path: "/dashboard",
    cutouts: [["subir", `e => e.matches("a, button") && e.innerText.trim() === "Subir cartas"`, "all", false]] },
];

fs.mkdirSync(OUT, { recursive: true });
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
const layout = {};
for (const p of PAGES) {
  const page = await browser.newPage();
  await page.setViewport(VIEWPORT);
  await page.goto(BASE + p.path, { waitUntil: "networkidle0", timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);
  await new Promise((r) => setTimeout(r, 1500)); // entrance animations settle
  await page.screenshot({ path: path.join(OUT, `${p.name}.png`) });
  const boxes = {};
  const hide = [];
  for (const [name, test, pick, hidden] of p.cutouts) {
    const all = await page.$$("body *");
    const found = [];
    for (const el of all) {
      const box = await el.evaluate((e, src) => (eval(src))(e) ? (({ x, y, width, height }) => ({ x, y, w: width, h: height }))(e.getBoundingClientRect()) : null, test);
      if (box && box.w > 0 && box.h > 0) found.push({ el, box });
    }
    if (!found.length) throw new Error(`${p.name}: no ${name}`);
    const chosen = pick === "smallest" ? [found.sort((a, b) => a.box.w * a.box.h - b.box.w * b.box.h)[0]] : found;
    boxes[name] = [];
    for (const [i, { el, box }] of chosen.entries()) {
      await el.screenshot({ path: path.join(OUT, `${p.name}-${name}${chosen.length > 1 ? i + 1 : ""}.png`) });
      boxes[name].push(box);
      if (hidden) hide.push(el);
    }
  }
  if (hide.length) {
    for (const el of hide) await el.evaluate((e) => { e.style.visibility = "hidden"; });
    await page.screenshot({ path: path.join(OUT, `${p.name}-empty.png`) });
  }
  layout[p.name] = boxes;
  await page.close();
  console.log(p.name, JSON.stringify(boxes));
}
fs.writeFileSync(path.join(OUT, "layout.json"), JSON.stringify(layout, null, 1));
await browser.close();
