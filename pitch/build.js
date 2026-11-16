// TALO 5-slide pitch deck in the original deck's clean style: one idea, one number, one photo per slide.
// Detail lives in the speaker notes (data.json).
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const D = JSON.parse(fs.readFileSync(__dirname + "/data.json", "utf8"));
const MEDIA = __dirname + "/media/";

const COL = {
  forest: "0E3B22", panel: "16583A", leaf: "15803D", mint: "B9D8C2", ghost: "EDE9DF", card: "F7F5EF",
  amber: "F2B24C", rust: "B45309", ink: "161B18", grey: "5F6862", white: "FFFFFF",
  live: "15803D", sandbox: "B45309", sim: "6B7280", planned: "7C3AED",
};
const FONT = "Aptos";
const W = 13.333, H = 7.5, M = 0.65, SPLIT = 6.1;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "TALO pitch";
pres.author = "TALO team";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

function t(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, fontFace: FONT, margin: 0, valign: "top", color: COL.ink }, o));
}
function kicker(slide, n, label, dark, x) {
  x = x === undefined ? M : x;
  slide.addShape(pres.shapes.LINE, { x, y: 0.62, w: 0.45, h: 0, line: { color: dark ? COL.amber : COL.rust, width: 1.5 } });
  t(slide, `${n}   ${label}`, { x: x + 0.6, y: 0.5, w: 6, h: 0.3, fontSize: 13, bold: true, valign: "middle",
    color: dark ? COL.amber : COL.rust });
}
function brand(slide, dark, n, x) {
  x = x === undefined ? M : x;
  slide.addImage({ path: MEDIA + (dark ? "image2.png" : "image6.png"), x, y: H - 0.85, w: 0.5, h: 0.45,
    altText: "TALO logo" });
  t(slide, "Good advice. Better yield.", { x: x + 0.65, y: H - 0.7, w: 3, h: 0.25, fontSize: 11,
    color: dark ? COL.white : COL.grey });
  if (n) t(slide, n, { x: (dark ? SPLIT : W) - M - 0.5, y: H - 0.7, w: 0.5, h: 0.25, fontSize: 11, bold: true,
    align: "right", color: dark ? COL.white : COL.ink });
}
function photo(slide, file, credit, left) {
  const x = left ? 0 : SPLIT, w = W - SPLIT;
  slide.addImage({ path: MEDIA + file, x, y: 0, w, h: H, sizing: { type: "cover", w, h: H }, altText: credit });
  t(slide, credit, { x: x + 0.2, y: H - 0.32, w: w - 0.4, h: 0.22, fontSize: 9, color: COL.white,
    align: left ? "left" : "right" });
}
function darkPanel(slide) {
  slide.background = { color: COL.forest };
}
function ghost(slide, n) {
  t(slide, n, { x: W - 3.3, y: -0.35, w: 3.2, h: 2.3, fontSize: 150, bold: true, color: COL.ghost, align: "right" });
}

// ---------------------------------------------------------------- 1. PROBLEM (original layout)
{
  const s = pres.addSlide();
  darkPanel(s);
  const PX = 6.0, PW = W - PX, PH = 5.6;
  s.addImage({ path: MEDIA + "image1.jpeg", x: PX, y: 0, w: PW, h: PH, sizing: { type: "cover", w: PW, h: PH },
    altText: "A farmer weeding her plot" });
  kicker(s, "01", "THE PROBLEM", true);
  t(s, "The knowledge exists.\nIt arrives too late.", { x: M, y: 0.95, w: PX - 2 * M, h: 1.3, fontSize: 34,
    bold: true, color: COL.white });
  t(s, "Mama Wanjiru walks to her plot at dawn. The rains have stopped. The seedlings she paid for are drying.",
    { x: M, y: 2.35, w: PX - 2 * M, h: 0.75, fontSize: 15, bold: true, color: COL.white });
  t(s, "1 : 1,380", { x: M, y: 3.1, w: PX - 2 * M, h: 1.1, fontSize: 70, bold: true, color: COL.amber });
  t(s, "Approximate extension officer to farmers in Kenya", { x: M, y: 4.25, w: PX - 2 * M, h: 0.3, fontSize: 14,
    bold: true, color: COL.white });
  t(s, "national target 1 : 600 · (MoALD / FSRP, 2025)", { x: M, y: 4.55, w: PX - 2 * M, h: 0.25, fontSize: 10,
    color: COL.mint });
  t(s, [
    { text: "Not a shortage of knowledge.", options: { color: COL.white, breakLine: true } },
    { text: "A shortage of timely support.", options: { color: COL.amber } },
  ], { x: M, y: 5.15, w: PX - 2 * M, h: 0.8, fontSize: 18, bold: true });
  // judges: named user + today's workaround, in the strip under the photo
  t(s, [
    { text: "OUR USER  ", options: { bold: true, color: COL.amber } },
    { text: "the county extension officer, who signs every message", options: { color: COL.white, breakLine: true } },
    { text: "TODAY  ", options: { bold: true, color: COL.amber } },
    { text: "farm visits, calls and WhatsApp groups, checked by hand", options: { color: COL.white } },
  ], { x: PX + 0.35, y: PH + 0.3, w: PW - 0.7, h: 0.75, fontSize: 13, paraSpaceAfter: 4 });
  t(s, "Illustrative photo: CIAT · Wikimedia Commons · CC BY-SA 2.0", { x: PX + 0.35, y: H - 0.38, w: PW - 0.7,
    h: 0.22, fontSize: 9, color: COL.mint, align: "right" });
  brand(s, true, null);
  t(s, "01", { x: PX - M - 0.5, y: H - 0.7, w: 0.5, h: 0.25, fontSize: 11, bold: true, align: "right", color: COL.white });
  s.addNotes(D.notes1);
}

// ---------------------------------------------------------------- 2. WHY NOW (original layout)
{
  const s = pres.addSlide();
  s.background = { color: COL.forest };
  const PW = 5.9, X = PW + 0.55, CW = W - X - M;
  s.addImage({ path: MEDIA + "image3.jpeg", x: 0, y: 0, w: PW, h: H, sizing: { type: "cover", w: PW, h: H },
    altText: "Drought-stressed maize" });
  t(s, "Maize, Siaya County · VickyOmondi · CC BY-SA 4.0", { x: 0.2, y: H - 0.32, w: PW - 0.4, h: 0.22, fontSize: 9,
    color: COL.white });
  kicker(s, "02", "WHY NOW", true, X);
  t(s, "What it costs to go without.", { x: X, y: 0.95, w: CW, h: 0.7, fontSize: 34, bold: true, color: COL.white });
  t(s, "Mama Wanjiru is not alone.", { x: X, y: 1.7, w: CW, h: 0.35, fontSize: 16, bold: true, color: COL.mint });

  const row = (y, items, boxed) => {
    if (boxed) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X, y, w: CW, h: 1.55, rectRadius: 0.08,
      fill: { color: COL.panel }, line: { color: COL.panel } });
    const cw = (CW - 0.4) / 3;
    items.forEach(([big, lab, src], i) => {
      const x = X + 0.2 + i * cw;
      t(s, big, { x, y: y + 0.15, w: cw - 0.1, h: 0.5, fontSize: 24, bold: true, color: COL.amber });
      t(s, lab, { x, y: y + 0.68, w: cw - 0.15, h: 0.5, fontSize: 12, color: COL.white });
      t(s, src, { x, y: y + 1.18, w: cw - 0.1, h: 0.25, fontSize: 9, color: COL.mint });
    });
  };
  row(2.25, D.why_top, true);
  row(3.95, D.why_bottom, false);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X, y: 5.65, w: CW, h: 0.85, rectRadius: 0.08,
    fill: { color: COL.amber }, line: { color: COL.amber } });
  t(s, "What if technology could help an officer decide which farmer needs attention first?",
    { x: X + 0.25, y: 5.72, w: CW - 0.5, h: 0.72, fontSize: 15, bold: true, color: COL.forest, valign: "middle" });
  s.addImage({ path: MEDIA + "image2.png", x: X, y: H - 0.85 + 0.25, w: 0.4, h: 0.36, altText: "TALO logo" });
  t(s, "Good advice. Better yield.", { x: X + 0.55, y: H - 0.5, w: 3, h: 0.25, fontSize: 11, color: COL.white });
  t(s, "02", { x: W - M - 0.5, y: H - 0.5, w: 0.5, h: 0.25, fontSize: 11, bold: true, align: "right", color: COL.white });
  s.addNotes(D.notes2);
}

// ---------------------------------------------------------------- 3. HOW IT WORKS
{
  const s = pres.addSlide();
  s.background = { color: COL.white };
  ghost(s, "03");
  kicker(s, "03", "HOW IT WORKS");
  t(s, "The agent gathers. The officer signs.", { x: M, y: 0.95, w: 10, h: 0.8, fontSize: 34, bold: true,
    color: COL.forest });

  const steps = [
    ["Gathers", "weather · plot history\nnearby pests · photo", COL.forest],
    ["Rules decide", "Plant · Spray · Hold", COL.forest],
    ["Officer signs", "nothing is sent\nbefore this", COL.rust],
    ["Delivered", "SMS · WhatsApp · voice", COL.forest],
  ];
  const cw = 2.6, gap = (W - 2 * M - 4 * cw) / 3, y0 = 2.35;
  steps.forEach(([h, d, c], i) => {
    const x = M + i * (cw + gap);
    s.addShape(pres.shapes.OVAL, { x: x + cw / 2 - 0.55, y: y0, w: 1.1, h: 1.1, fill: { color: c }, line: { color: c } });
    t(s, String(i + 1), { x: x + cw / 2 - 0.55, y: y0, w: 1.1, h: 1.1, fontSize: 34, bold: true, color: COL.white,
      align: "center", valign: "middle" });
    t(s, h, { x, y: y0 + 1.3, w: cw, h: 0.45, fontSize: 20, bold: true, align: "center",
      color: c === COL.rust ? COL.rust : COL.forest });
    t(s, d, { x, y: y0 + 1.8, w: cw, h: 0.7, fontSize: 14, align: "center", color: COL.grey });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + cw / 2 + 0.75, y: y0 + 0.55, w: cw + gap - 1.5, h: 0,
      line: { color: COL.mint, width: 2, endArrowType: "triangle" } });
  });

  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 5.2, w: W - 2 * M, h: 1.15, rectRadius: 0.1,
    fill: { color: COL.card }, line: { color: COL.card } });
  const live = [["LIVE", COL.live, "Weather · Local AI · MCP tools"], ["SANDBOX", COL.sandbox, "SMS · M-Pesa"],
    ["SIMULATED", COL.sim, "WhatsApp · Voice"], ["PLANNED", COL.planned, "USSD · Airtel Money"]];
  const lw = (W - 2 * M - 0.4) / 4;
  live.forEach(([lab, c, txt], i) => {
    const x = M + 0.2 + i * lw;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 5.38, w: 1.35, h: 0.32, rectRadius: 0.16,
      fill: { color: c }, line: { color: c } });
    t(s, lab, { x, y: 5.38, w: 1.35, h: 0.32, fontSize: 11, bold: true, color: COL.white, align: "center",
      valign: "middle" });
    t(s, txt, { x, y: 5.82, w: lw - 0.2, h: 0.35, fontSize: 14, color: COL.ink });
  });
  t(s, "Live demo →", { x: W - M - 2.5, y: H - 0.72, w: 2.5, h: 0.3, fontSize: 14, bold: true, align: "right",
    color: COL.rust });
  brand(s, false);
  s.addNotes(D.notes3);
}

// ---------------------------------------------------------------- 4. COST + WHO PAYS
{
  const s = pres.addSlide();
  s.background = { color: COL.white };
  ghost(s, "04");
  kicker(s, "04", "COST & WHO PAYS");
  t(s, "Farmers pay nothing. Institutions do.", { x: M, y: 0.95, w: 10, h: 0.8, fontSize: 34, bold: true,
    color: COL.forest });

  const px = M, py = 1.9, pw = 3.4, ph = 4.3;
  s.addImage({ path: MEDIA + "image21.jpeg", x: px, y: py, w: pw, h: 2.5, sizing: { type: "cover", w: pw, h: 2.5 },
    altText: "A farmer" });
  s.addShape(pres.shapes.RECTANGLE, { x: px, y: py + 2.5, w: pw, h: ph - 2.5, fill: { color: COL.forest },
    line: { color: COL.forest } });
  t(s, "KES 0", { x: px + 0.3, y: py + 2.8, w: pw - 0.6, h: 0.9, fontSize: 48, bold: true, color: COL.amber });
  t(s, "for the farmer", { x: px + 0.3, y: py + 3.7, w: pw - 0.6, h: 0.4, fontSize: 16, bold: true, color: COL.white });
  t(s, "Photo: Neil Palmer (CIAT) · Wikimedia Commons · CC BY-SA 2.0", { x: px, y: py + ph + 0.05, w: pw + 1,
    h: 0.2, fontSize: 8, color: COL.grey });

  const mx = 4.45;
  t(s, "KES 50", { x: mx, y: 1.95, w: 3.6, h: 0.9, fontSize: 54, bold: true, color: COL.forest });
  t(s, "per farmer, per month", { x: mx, y: 2.85, w: 3.6, h: 0.35, fontSize: 16, color: COL.grey });
  ["Counties", "Co-ops", "NGOs"].forEach((w, i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: mx + i * 1.2, y: 3.4, w: 1.1, h: 0.42, rectRadius: 0.21,
      fill: { color: COL.forest }, line: { color: COL.forest } });
    t(s, w, { x: mx + i * 1.2, y: 3.4, w: 1.1, h: 0.42, fontSize: 13, bold: true, color: COL.white,
      align: "center", valign: "middle" });
  });
  t(s, "pay from their extension budget, by M-Pesa or card", { x: mx, y: 3.95, w: 3.6, h: 0.6, fontSize: 13,
    color: COL.grey });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: mx, y: 5.15, w: 3.6, h: 1.0, rectRadius: 0.1,
    fill: { color: "FDF3E2" }, line: { color: "FDF3E2" } });
  t(s, "Price not yet tested with an institution: that is pilot step 1.", { x: mx + 0.2, y: 5.28, w: 3.2, h: 0.8,
    fontSize: 13, color: COL.rust, bold: true });

  // our cost + margin
  const cx = 8.45, cwid = W - M - cx;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y: 1.9, w: cwid, h: 4.3, rectRadius: 0.1,
    fill: { color: COL.card }, line: { color: COL.card } });
  t(s, "OUR COST PER SIGNED ADVICE", { x: cx + 0.25, y: 2.05, w: cwid - 0.5, h: 0.3, fontSize: 11, bold: true,
    color: COL.rust });
  t(s, "KES 16", { x: cx + 0.25, y: 2.35, w: cwid - 0.5, h: 0.75, fontSize: 40, bold: true, color: COL.forest });
  t(s, "≈ $0.12 · 34,904 tokens · 10 AI calls · measured", { x: cx + 0.25, y: 3.1, w: cwid - 0.5, h: 0.3,
    fontSize: 11, color: COL.grey });
  t(s, "MARGIN PER ADVICE · KES", { x: cx + 0.25, y: 3.6, w: cwid - 0.5, h: 0.3, fontSize: 11, bold: true,
    color: COL.rust });
  const labels = ["Pilot", "10×", "100×"], zeroY = 4.85, unit = 0.16, bw = 0.7;
  const slot = (cwid - 0.5) / 3;
  s.addShape(pres.shapes.LINE, { x: cx + 0.25, y: zeroY, w: cwid - 0.5, h: 0, line: { color: COL.grey, width: 1 } });
  D.margin_kes.forEach((v, i) => {
    const bx = cx + 0.25 + i * slot + (slot - bw) / 2, bh = Math.abs(v) * unit;
    const neg = v < 0, c = neg ? COL.rust : COL.leaf;
    s.addShape(pres.shapes.RECTANGLE, { x: bx, y: neg ? zeroY : zeroY - bh, w: bw, h: bh, fill: { color: c },
      line: { color: c }, objectName: "bar-" + labels[i] });
    t(s, (v > 0 ? "+" : "−") + Math.abs(v).toFixed(1), { x: bx - 0.3, y: neg ? zeroY + bh + 0.03 : zeroY - bh - 0.38,
      w: bw + 0.6, h: 0.35, fontSize: 15, bold: true, align: "center", color: c });
    t(s, labels[i], { x: bx - 0.3, y: neg ? zeroY - 0.32 : zeroY + 0.06, w: bw + 0.6, h: 0.28, fontSize: 12,
      align: "center", color: COL.grey });
  });
  t(s, "A loss at pilot size on today's server; profit from 10×.", { x: cx + 0.25, y: 5.82, w: cwid - 0.5, h: 0.3,
    fontSize: 12, color: COL.ink });
  brand(s, false);
  s.addNotes(D.notes4);
}

// ---------------------------------------------------------------- 5. THE ASK
{
  const s = pres.addSlide();
  darkPanel(s);
  photo(s, "image22.jpeg", "Photo: Cut angles · Wikimedia Commons · CC BY-SA 4.0");
  kicker(s, "05", "THE ASK", true);
  t(s, "Put TALO in the field.", { x: M, y: 1.0, w: SPLIT - 2 * M, h: 0.7, fontSize: 34, bold: true,
    color: COL.white });
  t(s, D.ask, { x: M, y: 1.9, w: SPLIT - 2 * M, h: 1.2, fontSize: 72, bold: true, color: COL.amber });
  t(s, "a 6-month pilot with one county", { x: M, y: 3.1, w: SPLIT - 2 * M, h: 0.35, fontSize: 16, bold: true,
    color: COL.white });
  const nums = [["500", "farmers"], ["2", "wards"], ["20", "lead farmers"]];
  const nw = (SPLIT - 2 * M) / 3;
  nums.forEach(([n, l], i) => {
    t(s, n, { x: M + i * nw, y: 3.85, w: nw, h: 0.7, fontSize: 36, bold: true, color: COL.amber });
    t(s, l, { x: M + i * nw, y: 4.55, w: nw, h: 0.35, fontSize: 14, color: COL.white });
  });
  t(s, "The answer arrives before the rain does.", { x: M, y: 5.35, w: SPLIT - 2 * M, h: 0.5, fontSize: 19,
    bold: true, italic: true, color: COL.mint });
  t(s, "Asante.", { x: M, y: 5.85, w: SPLIT - 2 * M, h: 0.6, fontSize: 30, bold: true, color: COL.white });
  brand(s, true, "05");
  s.addNotes(D.notes5);
}

pres.writeFile({ fileName: __dirname + "/TALO_Pitch_Deck_5_slides.pptx" }).then((f) => console.log("wrote", f));
