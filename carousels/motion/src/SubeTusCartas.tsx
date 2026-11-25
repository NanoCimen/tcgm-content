// Test reel: "sube-tus-cartas", 1080x1920, 30 fps, silent. Real signed-out screens of tcgm-beige.vercel.app
// (scripts/capture.mjs) under a 2.5D camera, with motion from video-shotcraft shot cards (Apache-2.0):
// - camera: PageCam (assets/lib/PageCam.tsx), CSS `zoom` for sharp text and its bezier(0.33, 0, 0.15, 1) ease
// - text: blur-slide (y, blur and opacity on one quint-out progress, ~4f word stagger)
// - rows: list-reveal (10f stagger, 24f window, scale 0.82, y 44, blur 8, soft back bezier(0.3, 1.18, 0.5, 1))
// Card thumbnails are covered with the official Pokémon TCG API images. Deterministic: no Date or Math.random.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import layout from "../public/live/layout.json";

export const DURATION = 440;

const GREEN = "#00e559";
const BG = "#031009";
const SOFT = "#e5e7eb";
const CAM = Easing.bezier(0.33, 0, 0.15, 1);
const OUT = Easing.out(Easing.poly(5));
const BACK = Easing.bezier(0.3, 1.18, 0.5, 1);
const LEFT = 72; // text column; the right edge stays clear of Instagram's buttons
const FOCAL: [number, number] = [520, 960];
const WINDOW = "linear-gradient(to bottom, transparent 0px, transparent 470px, #000 560px, #000 1420px, transparent 1500px)"; // where the camera's focus point lands, inside the safe area

const ramp = (f: number, start: number, dur: number, easing = OUT) =>
  interpolate(f, [start, start + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

const useFonts = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const faces = [
      new FontFace("Inter", `url(${staticFile("brand/Inter.ttf")})`, { weight: "100 900" }),
      new FontFace("Mono", `url(${staticFile("brand/JetBrainsMono-Bold.ttf")})`, { weight: "700" }),
      new FontFace("Mono", `url(${staticFile("brand/JetBrainsMono-Medium.ttf")})`, { weight: "500" }),
    ];
    Promise.all(faces.map((f) => f.load())).then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      continueRender(handle);
    });
  }, [handle]);
};

// ---- text -------------------------------------------------------------------------------------------------

const BlurWords: React.FC<{
  text: string; start: number; size: number; weight?: number; color?: string; stagger?: number; dur?: number;
  lineHeight?: number; tracking?: string; font?: string; width?: number;
}> = ({ text, start, size, weight = 900, color = "#fff", stagger = 4, dur = 22, lineHeight = 1.02, tracking = "-0.04em",
        font = "Inter", width = 900 }) => {
  const f = useCurrentFrame();
  let on = false;
  const words = text.split(" ").map((raw) => {
    const accent = on || raw.startsWith("*");
    if ((raw.match(/\*/g) || []).length % 2) on = !on;
    return { word: raw.replace(/\*/g, ""), accent };
  });
  return (
    <div style={{ display: "flex", flexWrap: "wrap", columnGap: "0.26em", width, fontFamily: font, fontWeight: weight,
                  fontSize: size, lineHeight, letterSpacing: tracking, color }}>
      {words.map(({ word, accent }, i) => {
        const p = ramp(f, start + i * stagger, dur);
        return (
          <span key={i} style={{ display: "inline-block", opacity: p, color: accent ? GREEN : undefined,
                                 transform: `translateY(${(1 - p) * 0.38 * size}px)`, filter: `blur(${(1 - p) * 18}px)` }}>
            {word}
          </span>
        );
      })}
    </div>
  );
};

const StepLabel: React.FC<{ n: number; title: string; start: number; end: number }> = ({ n, title, start, end }) => {
  const f = useCurrentFrame();
  const out = ramp(f, end - 10, 12, Easing.in(Easing.cubic));
  return (
    <div style={{ position: "absolute", left: LEFT, top: 270, opacity: 1 - out, filter: `blur(${out * 10}px)`,
                  transform: `translateY(${-out * 40}px)` }}>
      <BlurWords text={`Paso ${n}`} start={start} size={34} weight={700} font="Mono" tracking="0.04em" color={GREEN} />
      <div style={{ height: 14 }} />
      <BlurWords text={title} start={start + 4} size={92} />
    </div>
  );
};

const Caption: React.FC<{ text: string; start: number; end: number }> = ({ text, start, end }) => {
  const f = useCurrentFrame();
  const p = ramp(f, start, 18);
  const out = ramp(f, end - 10, 12, Easing.in(Easing.cubic));
  return (
    <div style={{ position: "absolute", left: LEFT, top: 1290, opacity: p * (1 - out),
                  transform: `translateY(${(1 - p) * 30}px)`, filter: `blur(${(1 - p) * 9 + out * 8}px)`,
                  padding: "18px 28px", borderRadius: 18, background: "rgba(3,16,9,0.93)",
                  border: "1.5px solid rgba(0,229,89,0.35)", fontFamily: "Inter", fontWeight: 700, fontSize: 44,
                  letterSpacing: "-0.02em", color: SOFT }}>
      {text}
    </div>
  );
};

// ---- the phone screen under a camera ----------------------------------------------------------------------

type Key = { f: number; cx: number; cy: number; zoom: number };

const Screen: React.FC<{
  src: string; keys: Key[]; enter: number; exit: number; children?: React.ReactNode; dim?: number;
}> = ({ src, keys, enter, exit, children, dim = 0 }) => {
  const f = useCurrentFrame();
  if (f < enter - 1 || f > exit + 16) return null;
  let a = keys[0], b = keys[keys.length - 1];
  for (let i = 0; i < keys.length - 1; i++) if (f >= keys[i].f && f <= keys[i + 1].f) { a = keys[i]; b = keys[i + 1]; break; }
  const t = a.f === b.f ? 1 : interpolate(f, [a.f, b.f], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: CAM });
  const lerp = (x: number, y: number) => x + (y - x) * t;
  const cx = lerp(a.cx, b.cx), cy = lerp(a.cy, b.cy), z = lerp(a.zoom, b.zoom);
  // enters from the right, leaves to the left (one push direction for the whole reel)
  const pin = ramp(f, enter, 16, CAM);
  const pout = ramp(f, exit, 16, Easing.in(Easing.cubic));
  const x = (1 - pin) * 1100 - pout * 1100;
  const blur = (1 - pin) * 10 + pout * 10;
  return (
    // a window between the step title and Instagram's caption area, with soft edges, so the zoomed page never
    // runs under the title
    <AbsoluteFill style={{ WebkitMaskImage: WINDOW, maskImage: WINDOW }}>
    <AbsoluteFill style={{ transform: `translateX(${x}px) scale(${1 - pout * 0.08})`, filter: blur > 0.05 ? `blur(${blur}px)` : undefined }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 390, height: 844, zoom: z,
                    transform: `translate(${FOCAL[0] / z - cx}px, ${FOCAL[1] / z - cy}px)`, borderRadius: 26,
                    overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.6)", outline: "1px solid rgba(255,255,255,0.12)" }}>
        <Img src={staticFile(src)} style={{ position: "absolute", width: 390, height: 844, filter: dim ? `brightness(${1 - dim})` : undefined }} />
        {children}
      </div>
    </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Tap: React.FC<{ x: number; y: number; at: number }> = ({ x, y, at }) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, 18, Easing.out(Easing.cubic));
  const press = interpolate(f, [at - 6, at, at + 8], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (f < at - 6 || f > at + 20) return null;
  return (
    <>
      <div style={{ position: "absolute", left: x - 11, top: y - 11, width: 22, height: 22, borderRadius: 11,
                    background: "rgba(255,255,255,0.9)", opacity: press, transform: `scale(${0.6 + press * 0.4})` }} />
      <div style={{ position: "absolute", left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: 30,
                    border: "2px solid rgba(255,255,255,0.85)", opacity: f >= at ? 1 - p : 0, transform: `scale(${0.3 + p * 0.9})` }} />
    </>
  );
};

// ---- scenes -----------------------------------------------------------------------------------------------

const Background: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 100% 0%, rgba(0,229,89,0.55) 0%, rgba(0,229,89,0.12) 32%, rgba(0,0,0,0) 55%),
                                      radial-gradient(circle at 0% 100%, rgba(0,229,89,0.10) 0%, rgba(0,0,0,0) 45%), ${BG}` }} />
);

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  if (f > 96) return null;
  const out = ramp(f, 80, 14, Easing.in(Easing.cubic));
  return (
    <div style={{ position: "absolute", left: LEFT, top: 560, transform: `translateY(${-out * 80}px) scale(${1 + ramp(f, 0, 90, CAM) * 0.03})`,
                  transformOrigin: "0 0", opacity: 1 - out, filter: `blur(${out * 14}px)` }}>
      {/* starts before frame 0 so the question already reads on the first frame */}
      <BlurWords text="Para coleccionistas" start={-22} size={34} weight={700} font="Mono" tracking="0.04em" color={GREEN} stagger={3} />
      <div style={{ height: 22 }} />
      <BlurWords text="¿Tienes cartas *guardadas* sin vender?" start={-20} stagger={3} size={124} width={900} />
      <div style={{ height: 40 }} />
      <BlurWords text="Véndelas en Tcg.rd, en 3 pasos." start={30} stagger={3} dur={20} size={52} weight={600} color={SOFT} tracking="-0.02em" />
    </div>
  );
};

const thumbs = [
  { src: "cards/me2pt5-222-ethans-magcargo.png", x: 68, y: 401 },
  { src: "cards/me2-106-meowth.png", x: 68, y: 499 },
];

const MarketRows: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {layout.market.row.map((box, i) => {
        const start = 302 + i * 10;
        const lin = interpolate(f, [start, start + 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const p = ramp(f, start, 24, BACK);
        const th = thumbs[i];
        return (
          <div key={i} style={{ position: "absolute", left: box.x, top: box.y, width: box.w, height: box.h, opacity: Math.min(1, lin * 2.2),
                                transform: `translateY(${(1 - p) * 44 / 2.4}px) scale(${0.82 + 0.18 * p})`, filter: `blur(${(1 - lin) * 8 / 2.4}px)` }}>
            <Img src={staticFile(`live/market-row${i + 1}.png`)} style={{ position: "absolute", width: box.w, height: box.h }} />
            {/* the official Pokémon TCG API image over the site's thumbnail */}
            <div style={{ position: "absolute", left: th.x - box.x - 1, top: th.y - box.y - 1, width: 50, height: 66, background: "#0b1f12" }} />
            <Img src={staticFile(th.src)} style={{ position: "absolute", left: th.x - box.x, top: th.y - box.y, width: 48, height: 64, objectFit: "contain" }} />
          </div>
        );
      })}
    </>
  );
};

const SubirPop: React.FC = () => {
  const f = useCurrentFrame();
  const b = layout.dashboard.subir[0];
  const pop = interpolate(f, [236, 242, 256], [1, 0.94, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: BACK });
  const glow = interpolate(f, [240, 252, 280], [0, 1, 0.35], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h, transform: `scale(${pop})`,
                  boxShadow: `0 0 ${24 * glow}px ${6 * glow}px rgba(0,229,89,${0.55 * glow})`, borderRadius: 8 }}>
      <Img src={staticFile("live/dashboard-subir.png")} style={{ width: b.w, height: b.h }} />
    </div>
  );
};

const Dialog: React.FC = () => {
  const f = useCurrentFrame();
  const d = layout.register.dialog[0];
  const p = ramp(f, 100, 26, BACK);
  const lin = interpolate(f, [100, 124], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: d.x, top: d.y, width: d.w, height: d.h, borderRadius: 24, overflow: "hidden",
                  opacity: Math.min(1, lin * 2.2), transform: `translateY(${(1 - p) * 60}px) scale(${0.88 + 0.12 * p})`,
                  boxShadow: "0 20px 60px rgba(0,0,0,0.6)" }}>
      <Img src={staticFile("live/register-dialog.png")} style={{ width: d.w, height: d.h }} />
      <EmailTyping />
    </div>
  );
};

// a fake address typed into the real email field (example.com is reserved for examples, RFC 2606: nobody's email)
const FAKE_EMAIL = "coleccionista@example.com";
const TYPE_AT = 132; // one character per frame, done by ~157, before the tap on Continuar (166)

const EmailTyping: React.FC = () => {
  const f = useCurrentFrame();
  const focus = ramp(f, 126, 8, Easing.out(Easing.cubic));
  const n = Math.max(0, Math.min(FAKE_EMAIL.length, f - TYPE_AT + 1));
  const typing = f >= TYPE_AT && n < FAKE_EMAIL.length;
  const caret = f >= 126 && (typing || Math.floor((f - TYPE_AT) / 8) % 2 === 0);
  return (
    <>
      {/* the field's focus ring (dialog coordinates, the capture is 3x) */}
      <div style={{ position: "absolute", left: 33.3, top: 153.3, width: 291.4, height: 49, borderRadius: 13,
                    border: "1.5px solid #00e559", opacity: focus, boxShadow: `0 0 ${10 * focus}px rgba(0,229,89,0.35)` }} />
      {/* covers the placeholder once the field is focused, then the typed text */}
      <div style={{ position: "absolute", left: 76, top: 165, width: 240, height: 27, background: "#111111", opacity: f >= 128 ? 1 : 0,
                    display: "flex", alignItems: "center", fontFamily: "Mono", fontWeight: 500, fontSize: 13.9, color: "#e5e7eb",
                    whiteSpace: "pre", paddingLeft: 2.3 }}>
        {FAKE_EMAIL.slice(0, n)}
        <span style={{ display: "inline-block", width: 1.5, height: 17, marginLeft: 1, background: "#e5e7eb", opacity: caret ? 1 : 0 }} />
      </div>
    </>
  );
};

const Close: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 380) return null;
  const p = ramp(f, 384, 26, BACK);
  const pill = ramp(f, 404, 18);
  return (
    <div style={{ position: "absolute", left: LEFT, top: 640 }}>
      <Img src={staticFile("brand/logo.png")} style={{ width: 150, opacity: Math.min(1, p * 1.6), transform: `scale(${0.7 + 0.3 * p})`,
                                                         transformOrigin: "0 50%", filter: `blur(${(1 - p) * 8}px)` }} />
      <div style={{ height: 50 }} />
      <BlurWords text="Vende en *Tcg.rd*" start={390} size={124} />
      <div style={{ height: 50 }} />
      <div style={{ display: "inline-block", padding: "22px 40px", borderRadius: 16, background: GREEN, color: "#000", fontFamily: "Mono",
                    fontWeight: 700, fontSize: 46, opacity: pill, transform: `translateY(${(1 - pill) * 30}px)`, filter: `blur(${(1 - pill) * 9}px)` }}>
        Link en la bio
      </div>
    </div>
  );
};

export const SubeTusCartas: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{ backgroundColor: BG, overflow: "hidden" }}>
      <Background />
      <Hook />

      {/* Paso 1: the real sign-up dialog rises, the camera pushes in, a tap on Continuar */}
      <Screen src="live/register-empty.png" enter={84} exit={180} dim={0.25}
              keys={[{ f: 84, cx: 195, cy: 420, zoom: 1.25 }, { f: 126, cx: 195, cy: 422, zoom: 1.6 }, { f: 168, cx: 195, cy: 452, zoom: 2.45 }]}>
        <Dialog />
        <Tap x={196} y={418} at={126} />
        <Tap x={195} y={483} at={166} />
      </Screen>
      <StepLabel n={1} title="Crea tu cuenta" start={92} end={186} />

      {/* Paso 2: the dashboard, the camera finds Subir cartas, a tap and the button answers */}
      <Screen src="live/dashboard.png" enter={180} exit={286}
              keys={[{ f: 180, cx: 195, cy: 420, zoom: 1.25 }, { f: 200, cx: 195, cy: 420, zoom: 1.25 }, { f: 236, cx: 262, cy: 300, zoom: 2.9 }]}>
        <SubirPop />
        <Tap x={270} y={270} at={240} />
      </Screen>
      <StepLabel n={2} title="Sube tus cartas" start={188} end={292} />
      <Caption text="Tú decides cuáles publicar." start={248} end={290} />

      {/* Paso 3: the real market; the live rows slide in with their real prices */}
      <Screen src="live/market-empty.png" enter={286} exit={378}
              keys={[{ f: 286, cx: 195, cy: 420, zoom: 1.25 }, { f: 330, cx: 195, cy: 478, zoom: 2.55 }]}>
        <MarketRows />
      </Screen>
      <StepLabel n={3} title="En el mercado" start={294} end={384} />
      <Caption text="Con tu precio en RD$." start={340} end={384} />

      <Close />
    </AbsoluteFill>
  );
};
