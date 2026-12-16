import { chromium } from "playwright";
import { timeline } from "../src/worldState.js";
import fs from "node:fs";
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
  channel: process.env.CHROMIUM_PATH ? undefined : "chromium",
});
try {
  const page = await browser.newPage();
  const sheets = [
    {
      id: "stress",
      title: "The last stores   /   Silence   /   The threshold",
      shots: [0, 60, 119, 120, 180, 239, 240, 277, 359].map((frame, i) => ({
        id: "T" + frame,
        title: ["S50   Granary", "S48   Marcus", "S84   Unbarred"][
          Math.floor(i / 3)
        ],
        frame,
      })),
    },
  ];
  if (!process.argv.includes("--stress"))
    for (let i = 0; i < 96; i += 16) {
      const rows = timeline.shots.slice(i, i + 16);
      sheets.push({
        id: "sheet-" + (1 + i / 16),
        title:
          rows[0].id + " — " + rows.at(-1).id + "     /     Midpoint review",
        shots: rows.map((q) => ({
          id: q.id,
          title: q.id + "   " + q.title,
          frame: Math.floor((q.start + q.end) / 2),
        })),
      });
    }
  for (let sheet of sheets)
    for (let mode of ["color", "gray"]) {
      let records = sheet.shots.map((s) => ({
        ...s,
        image:
          "data:image/png;base64," +
          fs.readFileSync("qc/frames/" + s.id + "-" + mode + ".png", "base64"),
      }));
      let url = await page.evaluate(
        async ({ records, mode, title }) => {
          const columns = records.length === 9 ? 3 : 4,
            w = columns === 3 ? 480 : 384,
            h = (w * 9) / 16,
            gap = 16,
            pad = 28,
            bar = 36,
            top = 110;
          const c = document.createElement("canvas");
          c.width = 2 * pad + (w + gap) * columns - gap;
          c.height =
            top + Math.ceil(records.length / columns) * (h + bar + gap) + 46;
          const ctx = c.getContext("2d"),
            gray = mode === "gray",
            accent = gray ? "#cecece" : "#d9ad7e";
          ctx.fillStyle = gray ? "#151515" : "#14181b";
          ctx.fillRect(0, 0, c.width, c.height);
          function label(x, y, t, font, color, align = "left") {
            ctx.font = font;
            ctx.fillStyle = color;
            ctx.textAlign = align;
            ctx.fillText(t, x, y);
          }
          label(
            pad,
            33,
            "536 AD      /      THE KEEPER                                     PHASE A     •     VISUAL REVIEW",
            "bold 14px sans-serif",
            accent,
          );
          label(pad, 80, title, "32px Georgia,serif", "#f4f4f4");
          label(
            c.width - pad,
            78,
            gray ? "GRAYSCALE     /     Y′ 709" : "COLOR     /     sRGB",
            "bold 15px sans-serif",
            accent,
            "right",
          );
          for (let i = 0; i < records.length; i++) {
            const a = records[i],
              x = pad + (i % columns) * (w + gap),
              y = top + Math.floor(i / columns) * (h + gap + bar);
            const img = new Image();
            img.src = a.image;
            await img.decode();
            ctx.drawImage(img, x, y, w, h);
            label(x, y + h + 24, a.title, "bold 14px sans-serif", "#e3e3e3");
            label(
              x + w,
              y + h + 24,
              "F " + a.frame,
              "13px monospace",
              accent,
              "right",
            );
          }
          label(
            pad,
            c.height - 22,
            "30 FPS    /    " +
              (columns === 3
                ? "STRESS CUT   •   12 SECONDS   •   LOCAL FRAME NUMBERS"
                : "MASTER FRAME NUMBERS   •   PROVISIONAL CUT"),
            "13px sans-serif",
            accent,
          );
          label(
            c.width - pad,
            c.height - 22,
            "REVIEW WITHOUT SOUND",
            "13px sans-serif",
            "#aaa",
            "right",
          );
          return c.toDataURL();
        },
        { records, mode, title: sheet.title },
      );
      fs.writeFileSync(
        "qc/" + sheet.id + "-" + mode + ".png",
        Buffer.from(url.split(",")[1], "base64"),
      );
    }
} finally {
  await browser.close();
}
