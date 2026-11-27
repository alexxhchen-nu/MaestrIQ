import React from 'react';
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { EASE, FONT, Grain, SpeedBlur, Vignette, bezier, mix, ramp, softShadow, velocity } from './_fixtures/Polish';
import { Dust, Stage, alpha, glow } from './_fixtures/Look';
import { DesignStage, E, lerp, seg } from './_fixtures/Motion';

// ── 1. Master Timeline & Shots (Single Source of Truth) ─────────────────────
// ~24.0s @ 30fps (720 frames)
export const MAESTRIQ_SHOTS = {
  open: { from: 0, duration: 105 },     // 0.0s–3.5s: brand-ink-open (Purple textart.sh ASCII + MaestrIQ letterpress + 1s hold)
  terminal: { from: 105, duration: 245 }, // 3.5s–11.7s: terminal-3d (3D spatial flyover across 3 MaestrIQ CLI stations)
  title1: { from: 350, duration: 50 },  // 11.7s–13.3s: paper-title-card ("Three safety tiers. *Zero* silent overwrites.")
  stack: { from: 400, duration: 185 },  // 13.3s–19.5s: list-stack-press (5 category cards stack with press bounce + DigitRoll 0->5)
  outro: { from: 585, duration: 135 },  // 19.5s–24.0s: logo-shrink-wordmark-lockup (Purple neon ring shrinks to [✓]_ badge + MaestrIQ lockup)
} as const;

export const MAESTRIQ_TOTAL = 720;

// ── 2. Purple Visual Tokens (Frozen from MaestrIQ README & CLI) ─────────────
export const TOKENS = {
  bgDeep: '#0D0814',
  bgSurface: '#150C24',
  bgCard: '#1B102E',
  ink: '#FAF5FF',
  muted: '#D8B4FE',
  dim: '#9F7AEA',
  purple: '#A855F7',
  fuchsia: '#E879F9',
  violet: '#7E22CE',
  green: '#4ADE80',
  amber: '#FBBF24',
  rose: '#FB7185',
};

const PURPLE_STAGE_LOOK = {
  name: 'purple',
  bg: ['#180d2c', '#11081f', '#090410'] as [string, string, string],
  light: '#6b21a8',
  accent: '#c084fc',
  accent2: '#4c1d95',
  onAccent: '#090410',
  ink: '#faf5ff',
  ink2: '#d8b4fe',
  ink3: '#9f7aea',
  panel: ['#1e1136', '#140b24'] as [string, string],
  line: 'rgba(216,180,254,0.16)',
};

// ── 3. Shot 1: ShotBrandOpen (brand-ink-open adapted to Purple textart.sh) ──
export const SCENE_OPEN_DEFAULTS = {
  wordmark: 'MaestrIQ',
  wordmarkSize: 118,
  kicker: 'PLAIN-ENGLISH FILE ORCHESTRATION · 3-TIER GUARDRAILS',
  kickerSize: 22,
  ink: TOKENS.ink,
  accent: TOKENS.fuchsia,
  muted: TOKENS.muted,
  bg: TOKENS.bgDeep,
};

const ASCII_BANNER = [
  '███╗   ███╗ █████╗ ███████╗███████╗████████╗██████╗ ██╗ ██████╗ ',
  '████╗ ████║██╔══██╗██╔════╝██╔════╝╚══██╔══╝██╔══██╗██║██╔═══██╗',
  '██╔████╔██║███████║█████╗  ███████╗   ██║   ██████╔╝██║██║   ██║',
  '██║╚██╔╝██║██╔══██║██╔══╝  ╚════██║   ██║   ██╔══██╗██║██║▄▄ ██║',
  '██║ ╚═╝ ██║██║  ██║███████╗███████║   ██║   ██║  ██║██║╚██████╔╝',
  '╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝ ╚══▀▀═╝ ',
];
const ASCII_COLORS = ['#F0ABFC', '#E879F9', '#D946EF', '#C084FC', '#A855F7', '#9333EA'];

export const ShotBrandOpen: React.FC<Partial<typeof SCENE_OPEN_DEFAULTS>> = (props) => {
  const D = { ...SCENE_OPEN_DEFAULTS, ...props };
  const frame = useCurrentFrame();

  // Crosshair draw-on (0->18f), fades (24->34f)
  const vDraw = interpolate(frame, [0, 9], [100, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.3, 0, 0.2, 1),
  });
  const hDraw = interpolate(frame, [8, 18], [100, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.linear,
  });
  const crossFade = interpolate(frame, [24, 34], [1, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  // ASCII textart.sh block reveal (12->36f)
  const asciiIn = interpolate(frame, [10, 30], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.2, 0.8, 0.2, 1),
  });

  // Kicker typewriter (30->~66f)
  const perChar = 0.65;
  const kickStart = 30;
  const kickChars = Math.floor(Math.max(0, frame - kickStart) / perChar);
  const kickDone = kickStart + D.kicker.length * perChar;
  const cursorOn = (() => {
    if (frame < kickStart) return false;
    if (frame < kickDone) return true;
    if (frame > 96) return false;
    return Math.floor((frame - kickDone) / 3) % 2 === 0;
  })();

  // Hold complete lockup for >1s (64->96f = 32 frames hold), then dissolve out (97->105f)
  const brandOut = interpolate(frame, [97, 105], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.4, 0, 0.5, 1),
  });
  const brandOpacity = 1 - brandOut;
  const groupY = -brandOut * 40;
  const groupScale = 1 - brandOut * 0.12;

  return (
    <AbsoluteFill style={{ backgroundColor: D.bg, justifyContent: 'center', alignItems: 'center' }}>
      {/* Subtle purple radial glow & grid */}
      <div style={{
        position: 'absolute', inset: 0,
        background: 'radial-gradient(circle at 50% 42%, rgba(168,85,247,0.22) 0%, rgba(13,8,20,0) 65%)',
      }} />
      <div style={{ textAlign: 'center', opacity: brandOpacity, transform: `translateY(${groupY}px) scale(${groupScale})` }}>
        {/* Crosshair */}
        <svg width={58} height={58} viewBox="0 0 64 64" style={{ display: 'block', margin: '0 auto 18px', opacity: crossFade }}>
          <line x1={32} y1={2} x2={32} y2={62} stroke={D.accent} strokeWidth={5} strokeLinecap="round" pathLength={100} strokeDasharray={100} strokeDashoffset={vDraw} />
          <line x1={2} y1={32} x2={62} y2={32} stroke={D.accent} strokeWidth={5} strokeLinecap="round" pathLength={100} strokeDasharray={100} strokeDashoffset={hDraw} />
        </svg>

        {/* Purple textart.sh ASCII Banner Box */}
        <div style={{
          display: 'inline-block', padding: '22px 38px', borderRadius: 20,
          background: 'rgba(21,12,36,0.88)', border: '1.5px solid #6B21A8',
          boxShadow: '0 24px 70px rgba(0,0,0,0.65), 0 0 50px rgba(168,85,247,0.16)',
          marginBottom: 28, opacity: asciiIn,
          transform: `translateY(${(1 - asciiIn) * 18}px)`,
        }}>
          <div style={{
            display: 'flex', justifyContent: 'space-between', marginBottom: 12,
            fontFamily: FONT.mono, fontSize: 15, fontWeight: 700, color: '#C084FC', letterSpacing: '0.1em',
          }}>
            <span style={{ background: '#2E1065', padding: '3px 10px', borderRadius: 6 }}>textart.sh</span>
            <span>v0.1.0 · PYTHON 3.12+ · CONDUCTOR SDD</span>
          </div>
          <pre style={{
            margin: 0, fontFamily: FONT.mono, fontSize: 16.5, lineHeight: 1.22, fontWeight: 700, textAlign: 'left',
          }}>
            {ASCII_BANNER.map((line, idx) => (
              <div key={idx} style={{ color: ASCII_COLORS[idx] }}>{line}</div>
            ))}
          </pre>
        </div>

        {/* Wordmark glyph-by-glyph letterpress */}
        <div style={{
          fontFamily: FONT.sans, fontSize: D.wordmarkSize, fontWeight: 800, color: D.ink,
          letterSpacing: '-0.02em', lineHeight: 1, whiteSpace: 'pre',
          display: 'flex', justifyContent: 'center', alignItems: 'flex-end',
        }}>
          {D.wordmark.split('').map((ch, i) => {
            const delay = 10 + i * 3;
            const t = interpolate(frame, [delay, delay + 12], [0, 1], {
              extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.2, 0.7, 0.25, 1),
            });
            const glintCenter = delay + 12;
            const glint = interpolate(frame, [glintCenter - 4, glintCenter, glintCenter + 4], [0, 1, 0], {
              extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
            });
            return (
              <span key={i} style={{
                position: 'relative', display: 'inline-block', opacity: t,
                transform: `scale(${1.6 - 0.6 * t})`, transformOrigin: 'center bottom',
                filter: `blur(${(1 - t) * 6}px)`,
                color: i >= 6 ? D.accent : D.ink,
              }}>
                {ch}
                <span style={{
                  position: 'absolute', left: '50%', bottom: -8, transform: 'translateX(-50%)',
                  width: `${glint * 100}%`, height: 3, background: D.accent, opacity: glint, borderRadius: 2,
                }} />
              </span>
            );
          })}
        </div>

        {/* Mono kicker typewriter */}
        <div style={{
          fontFamily: FONT.mono, fontSize: D.kickerSize, letterSpacing: '0.14em', color: D.muted,
          marginTop: 28, height: 30, display: 'flex', justifyContent: 'center', alignItems: 'center',
        }}>
          <span style={{ whiteSpace: 'pre' }}>{D.kicker.slice(0, kickChars)}</span>
          <span style={{
            display: 'inline-block', width: 13, height: 24, marginLeft: 6,
            background: D.accent, opacity: cursorOn ? 0.9 : 0,
          }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ── 4. Shot 2: ShotTerminal3D (terminal-3d adapted to MaestrIQ 3-step CLI) ──
const W = 1220;
const H = 640;
const PERSP = 1800;
const FLOOR_Y = 500;

type Pose = { x: number; y: number; z: number; ry: number };
const POSES: Pose[] = [
  { x: -1500, y: -30, z: -220, ry: 24 },
  { x: 0, y: 30, z: 260, ry: -14 },
  { x: 1520, y: -40, z: -160, ry: 28 },
];
const VIEW = [9, -8, 10];
const TILT = -4;
const FLY = [[62, 92], [152, 182]] as const;
const TYPE_AT = [8, 94, 184];
const PULL_PEAK = 1250;

const rand = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

const camAt3D = (f: number) => {
  let s = 0;
  let pull = 260 * (1 - ramp(f, 0, 24, EASE.out));
  FLY.forEach(([a, b], i) => {
    const u = ramp(f, a, b - a, EASE.swift);
    s += u;
    const raw = Math.min(1, Math.max(0, (f - a) / (b - a)));
    pull += Math.sin(Math.PI * Math.pow(raw, 0.85)) * PULL_PEAK * (i === 0 ? 1 : 1.05);
  });
  pull -= 36 * ramp(f, 220, 25, EASE.smooth);
  const i0 = Math.min(1, Math.floor(s));
  const k = s - i0;
  const a = POSES[i0], b = POSES[i0 + 1];
  const pose: Pose = { x: mix(a.x, b.x, k), y: mix(a.y, b.y, k), z: mix(a.z, b.z, k), ry: mix(a.ry, b.ry, k) };
  const view = mix(VIEW[i0], VIEW[i0 + 1], k);
  return { s, pull, pose, yaw: view - pose.ry };
};

const project3D = (cam: ReturnType<typeof camAt3D>, p: [number, number, number]) => {
  const x0 = p[0] - cam.pose.x, y0 = p[1] - cam.pose.y, z0 = p[2] - cam.pose.z;
  const ty = (cam.yaw * Math.PI) / 180, tx = (TILT * Math.PI) / 180;
  const x1 = x0 * Math.cos(ty) + z0 * Math.sin(ty);
  const z1 = -x0 * Math.sin(ty) + z0 * Math.cos(ty);
  const y2 = y0 * Math.cos(tx) - z1 * Math.sin(tx);
  const z2 = y0 * Math.sin(tx) + z1 * Math.cos(tx) - cam.pull;
  return { x: x1, y: y2, z: z2 };
};
const toScreen3D = (q: { x: number; y: number; z: number }) => {
  const k = PERSP / (PERSP - q.z);
  return { x: 960 + q.x * k, y: 540 + q.y * k, k };
};

const Floor3D: React.FC<{ cam: ReturnType<typeof camAt3D> }> = ({ cam }) => {
  const segs: React.ReactNode[] = [];
  const CELL = 240;
  const near = PERSP - 120;
  const line = (a: [number, number, number], b: [number, number, number], key: string) => {
    const N = 8;
    for (let j = 0; j < N; j++) {
      const pa = project3D(cam, [mix(a[0], b[0], j / N), a[1], mix(a[2], b[2], j / N)]);
      const pb = project3D(cam, [mix(a[0], b[0], (j + 1) / N), a[1], mix(a[2], b[2], (j + 1) / N)]);
      if (pa.z > near || pb.z > near) continue;
      const depth = PERSP - (pa.z + pb.z) / 2;
      const op = Math.max(0, Math.min(1, 1.25 - depth / 4200));
      if (op < 0.02) continue;
      const sa = toScreen3D(pa), sb = toScreen3D(pb);
      segs.push(<line key={`${key}${j}`} x1={sa.x} y1={sa.y} x2={sb.x} y2={sb.y} strokeOpacity={op * op} />);
    }
  };
  for (let i = -14; i <= 14; i++) line([i * CELL, FLOOR_Y, -3600], [i * CELL, FLOOR_Y, 2400], `c${i}`);
  for (let j = -15; j <= 10; j++) line([-3400, FLOOR_Y, j * CELL], [3400, FLOOR_Y, j * CELL], `r${j}`);
  return (
    <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
      <g stroke={alpha(TOKENS.purple, 0.36)} strokeWidth={1.4}>{segs}</g>
    </svg>
  );
};

const FloorPool3D: React.FC<{ cam: ReturnType<typeof camAt3D>; i: number; on: number }> = ({ cam, i, on }) => {
  if (on < 0.02) return null;
  const p = POSES[i];
  const q = project3D(cam, [p.x, FLOOR_Y, p.z]);
  if (q.z > PERSP - 200) return null;
  const s = toScreen3D(q);
  const w = 1500 * s.k, h = 260 * s.k;
  return (
    <div style={{
      position: 'absolute', left: s.x - w / 2, top: s.y - h / 2, width: w, height: h, borderRadius: '50%',
      background: `radial-gradient(ellipse 50% 50% at 50% 50%, ${alpha(TOKENS.purple, 0.28 * on)} 0%, ${alpha(TOKENS.purple, 0.09 * on)} 45%, ${alpha(TOKENS.purple, 0)} 72%)`,
    }} />
  );
};

const BackLight3D: React.FC<{ cam: ReturnType<typeof camAt3D>; i: number; on: number }> = ({ cam, i, on }) => {
  if (on < 0.02) return null;
  const p = POSES[i];
  const q = project3D(cam, [p.x, p.y - 60, p.z - 300]);
  if (q.z > PERSP - 200) return null;
  const s = toScreen3D(q);
  const w = 2500 * s.k, h = 1250 * s.k;
  return (
    <div style={{
      position: 'absolute', left: s.x - w / 2, top: s.y - h / 2, width: w, height: h, borderRadius: '50%',
      background: `radial-gradient(ellipse 50% 50% at 50% 50%, ${alpha('#e9d5ff', 0.28 * on)} 0%, ${alpha('#a855f7', 0.12 * on)} 46%, ${alpha('#7e22ce', 0)} 72%)`,
    }} />
  );
};

type Seg = [string, string];
type Line = { mark?: 'spin' | 'pass'; segs: Seg[]; at: number; big?: boolean };
const C3 = { key: TOKENS.dim, val: TOKENS.ink, dim: TOKENS.muted, ok: TOKENS.green, warn: TOKENS.amber };

type Win = { step: string; name: string; path: string; cmd: string; lines: Line[] };
const WINS: Win[] = [
  {
    step: '01', name: 'scan · READ_ONLY', path: '~/Downloads', cmd: 'agent demo --path ./Downloads',
    lines: [
      { mark: 'spin', at: 0, segs: [['planner    ', C3.key], ['Zero-Config Smart Fallback', C3.val]] },
      { mark: 'spin', at: 4, segs: [['safety     ', C3.key], ['LOW RISK · READ_ONLY', C3.ok], [' (auto-runs)', C3.dim]] },
      { mark: 'spin', at: 8, segs: [['detected   ', C3.key], ['5 files across 4 categories', C3.val]] },
      { mark: 'pass', at: 14, segs: [['verified   ', C3.ok], ['[✓] 0 files modified during scan', C3.val]] },
    ],
  },
  {
    step: '02', name: 'organize · WRITE_SAFE', path: '~/Downloads', cmd: 'agent run "Organize & verify"',
    lines: [
      { at: 0, segs: [] }, // progress bar
      { at: 10, segs: [['MOVE ', C3.warn], [' invoice_march.pdf  ', C3.val], ['→ Documents/', C3.dim]] },
      { at: 14, segs: [['MOVE ', C3.warn], [' vacation_photo.jpg ', C3.val], ['→ Images/', C3.dim]] },
      { at: 18, segs: [['SAFE ', C3.ok], [' note.txt           ', C3.val], ['→ Documents/note_1.txt', C3.dim]] },
      { mark: 'pass', at: 24, segs: [['[✓] Verified', C3.ok], [' · ', C3.dim], ['5 files sorted · 0 overwrites', C3.val]] },
    ],
  },
  {
    step: '03', name: 'report · SQLITE AUDIT', path: '~/Downloads', cmd: 'agent history --limit 5',
    lines: [
      { mark: 'spin', at: 0, segs: [['report     ', C3.key], ['organization_report.md', C3.val], [' · saved', C3.dim]] },
      { mark: 'spin', at: 4, segs: [['audit db   ', C3.key], ['~/.agentic_platform/history.db', C3.val]] },
      { mark: 'spin', at: 8, segs: [['recovery   ', C3.key], ['Retry / Skip / Cancel ready', C3.val]] },
      { at: 15, big: true, segs: [] },
    ],
  },
];

const charTimes = (cmd: string, seed: number) => {
  const out: number[] = [];
  let t = 0;
  for (let k = 0; k < cmd.length; k++) {
    out.push(t);
    const c = cmd[k];
    t += 0.55 + rand(seed * 31 + k) * 0.45 + (c === ' ' ? 0.35 : 0);
  }
  return { out, end: t };
};
const TYPING = WINS.map((w, i) => charTimes(w.cmd, i + 3));
const enterAt = (i: number) => TYPE_AT[i] + TYPING[i].end + 2;
const SPIN = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'];

const Mark: React.FC<{ kind: 'spin' | 'pass'; t: number }> = ({ kind, t }) => {
  const done = kind === 'pass' || t > 6;
  return (
    <span style={{ display: 'inline-block', width: '1.6em', color: done ? C3.ok : C3.dim }}>
      {done ? '✓' : SPIN[Math.floor(t * 1.5) % SPIN.length]}
    </span>
  );
};

const TerminalWin: React.FC<{ i: number; frame: number; focus: number }> = ({ i, frame, focus }) => {
  const w = WINS[i];
  const t0 = TYPE_AT[i];
  const tf = frame - t0;
  const n = TYPING[i].out.filter((x) => x <= tf).length;
  const typing = tf >= 0 && n < w.cmd.length;
  const ent = enterAt(i);
  const caretOn = typing || Math.floor((frame - (tf < 0 ? 0 : t0 + TYPING[i].end)) / 8) % 2 === 0;
  const out0 = ent + 2;
  const lineIn = (at: number) => ramp(frame, out0 + at, 6, EASE.snappy);

  return (
    <div style={{
      position: 'absolute', inset: 0, borderRadius: 22, overflow: 'hidden',
      background: 'linear-gradient(180deg, #1d1033 0%, #140a24 35%, #0d0618 100%)',
      boxShadow: `inset 0 0 0 1.5px ${alpha('#e9d5ff', 0.14 + 0.1 * focus)}, inset 0 2px 0 ${alpha('#ffffff', 0.08 + 0.1 * focus)}`,
      fontFamily: FONT.mono,
    }}>
      <div style={{
        position: 'absolute', left: 0, top: 0, right: 0, height: 72, display: 'flex', alignItems: 'center',
        padding: '0 30px', gap: 14, borderBottom: `1.5px solid ${alpha('#e9d5ff', 0.1)}`,
        background: `linear-gradient(180deg, ${alpha('#a855f7', 0.12)}, ${alpha('#a855f7', 0)})`,
      }}>
        <div style={{ width: 15, height: 15, borderRadius: 8, background: '#F43F5E' }} />
        <div style={{ width: 15, height: 15, borderRadius: 8, background: '#FBBF24' }} />
        <div style={{ width: 15, height: 15, borderRadius: 8, background: '#4ADE80' }} />
        <div style={{ marginLeft: 20, fontSize: 24, fontWeight: 800, color: TOKENS.fuchsia, letterSpacing: '0.04em' }}>{w.step}</div>
        <div style={{ fontSize: 23, fontWeight: 600, color: TOKENS.muted }}>{w.name}</div>
        <div style={{ marginLeft: 'auto', fontSize: 21, color: TOKENS.dim }}>{w.path} — maestriq</div>
      </div>

      <div style={{ position: 'absolute', left: 52, top: 120, fontSize: 42, fontWeight: 700, color: TOKENS.ink, whiteSpace: 'pre', lineHeight: 1 }}>
        <span style={{ color: TOKENS.fuchsia }}>❯ </span>
        {w.cmd.slice(0, Math.max(0, n))}
        {frame < ent + 1 && (
          <span style={{
            display: 'inline-block', width: '0.56em', height: '1.06em', marginLeft: 4, verticalAlign: '-0.15em',
            borderRadius: 3, background: TOKENS.fuchsia, opacity: caretOn ? 0.95 : 0,
          }} />
        )}
      </div>

      <div style={{ position: 'absolute', left: 52, right: 52, top: 215 }}>
        {w.lines.map((ln, k) => {
          const p = lineIn(ln.at);
          if (p <= 0) return null;
          const lt = frame - (out0 + ln.at);
          const style: React.CSSProperties = {
            position: 'absolute', left: 0, top: k * 70, fontSize: 34, fontWeight: 500, whiteSpace: 'pre', lineHeight: 1,
            opacity: Math.min(1, p * 1.8), transform: `translateX(${((1 - p) * -10).toFixed(2)}px)`,
          };
          if (i === 1 && k === 0) {
            const c = ramp(frame, out0, 20, EASE.out);
            const N = 20;
            return (
              <div key={k} style={{ ...style, display: 'flex', alignItems: 'center', gap: 20 }}>
                <div style={{ display: 'flex', gap: 5 }}>
                  {Array.from({ length: N }, (_, j) => (
                    <div key={j} style={{
                      width: 18, height: 32, borderRadius: 4,
                      background: j < Math.round(c * N) ? TOKENS.purple : alpha(TOKENS.ink, 0.12),
                    }} />
                  ))}
                </div>
                <span style={{ color: TOKENS.ink, fontVariantNumeric: 'tabular-nums', fontWeight: 700 }}>
                  {String(Math.round(c * 5)).padStart(1, ' ')} / 5 files
                </span>
                <span style={{ color: TOKENS.amber, fontSize: 28 }}>PREVIEW APPROVED</span>
              </div>
            );
          }
          if (ln.big) {
            const pop = ramp(frame, out0 + ln.at, 14, EASE.overshoot);
            const g = ramp(frame, out0 + ln.at, 26, EASE.out);
            const pulse = 0.55 + 0.45 * Math.cos(Math.max(0, lt) / 6);
            return (
              <div key={k} style={{
                ...style, top: k * 70 + 12, display: 'flex', alignItems: 'center', gap: 24,
                transform: `translateX(${((1 - p) * -10).toFixed(2)}px) scale(${mix(0.94, 1, pop).toFixed(4)})`, transformOrigin: 'left center',
              }}>
                <div style={{
                  display: 'flex', alignItems: 'center', gap: 14, height: 54, padding: '0 22px', borderRadius: 12,
                  background: TOKENS.green, color: '#052e16', fontSize: 28, fontWeight: 800, letterSpacing: '0.06em',
                  boxShadow: `0 0 ${(40 * g).toFixed(1)}px ${alpha(TOKENS.green, 0.48 * g)}`,
                }}>
                  <div style={{ width: 13, height: 13, borderRadius: 7, background: '#052e16', opacity: 0.4 + 0.6 * pulse }} />
                  [✓] VERIFIED
                </div>
                <span style={{ fontSize: 44, fontWeight: 700, color: TOKENS.fuchsia, letterSpacing: '-0.01em', textShadow: glow(TOKENS.fuchsia, 0.55 * g) }}>
                  organization_report.md
                </span>
              </div>
            );
          }
          return (
            <div key={k} style={style}>
              {ln.mark && <Mark kind={ln.mark} t={lt} />}
              {ln.segs.map(([s, c], j) => <span key={j} style={{ color: c }}>{s}</span>)}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const ShotTerminal3D: React.FC = () => {
  const frame = useCurrentFrame();
  const cam = camAt3D(frame);
  const v = cam.pose;
  const a = camAt3D(frame - 0.5), b = camAt3D(frame + 0.5);
  const kS = PERSP / (PERSP + cam.pull);
  const vx = -(b.pose.x - a.pose.x) * kS;
  const vy = -(b.pose.y - a.pose.y) * kS;
  const world = `translateZ(${(-cam.pull).toFixed(2)}px) rotateX(${TILT}deg) rotateY(${cam.yaw.toFixed(3)}deg) translate3d(${(-v.x).toFixed(2)}px,${(-v.y).toFixed(2)}px,${(-v.z).toFixed(2)}px)`;

  return (
    <AbsoluteFill style={{ background: TOKENS.bgDeep }}>
      <Stage look={PURPLE_STAGE_LOOK} keyLight={{ x: 0.36, y: -0.06 }} fill={{ x: 0.82, y: 1.0 }} horizon={0.47} intensity={1} breathe={0.4}>
        <Floor3D cam={cam} />
        {[0, 1, 2].map((i) => (
          <BackLight3D key={`b${i}`} cam={cam} i={i} on={Math.max(0, 1 - Math.abs(cam.s - i))} />
        ))}
        {[0, 1, 2].map((i) => (
          <FloorPool3D key={i} cam={cam} i={i} on={Math.max(0, 1 - Math.abs(cam.s - i))} />
        ))}
        <Dust look={PURPLE_STAGE_LOOK} count={36} seed={5} drift={0.35} opacity={0.45} />
      </Stage>
      <SpeedBlur vx={vx} vy={vy} amount={0.14} max={10}>
        <div style={{ position: 'absolute', inset: 0, perspective: PERSP, overflow: 'hidden' }}>
          <div style={{ position: 'absolute', left: 960, top: 540, width: 0, height: 0, transformStyle: 'preserve-3d', transform: world }}>
            {POSES.map((p, i) => {
              const wide = Math.min(1, Math.max(0, cam.pull / PULL_PEAK));
              const focus = Math.min(1, Math.max(0, 1 - Math.abs(cam.s - i) * 1.25) + wide * 0.45);
              const blur = (1 - focus) * 3;
              return (
                <React.Fragment key={i}>
                  <div style={{
                    position: 'absolute', left: -W / 2 - 120, top: -H / 2 - 270, whiteSpace: 'nowrap',
                    transform: `translate3d(${p.x}px,${p.y}px,${p.z - 380}px) rotateY(${p.ry}deg)`,
                    fontFamily: FONT.sans, fontSize: 540, fontWeight: 800, lineHeight: 1, letterSpacing: '-0.05em',
                    color: 'transparent', WebkitTextStroke: `2.5px ${alpha(TOKENS.purple, 0.1 + 0.32 * focus)}`,
                  }}>{WINS[i].step}</div>
                  <div style={{
                    position: 'absolute', left: -W / 2, top: -H / 2, width: W, height: H,
                    transform: `translate3d(${p.x}px,${p.y}px,${p.z}px) rotateY(${p.ry}deg)`,
                    borderRadius: 22,
                    boxShadow: `0 50px 120px rgba(0,0,0,0.78), 0 0 0 1px rgba(168,85,247,0.3), 0 0 90px ${alpha(TOKENS.purple, 0.14 * focus)}`,
                    filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px) brightness(${(0.62 + 0.38 * focus).toFixed(3)})` : undefined,
                    opacity: 0.72 + 0.28 * focus,
                  }}>
                    <TerminalWin i={i} frame={frame} focus={focus} />
                  </div>
                </React.Fragment>
              );
            })}
          </div>
        </div>
      </SpeedBlur>
    </AbsoluteFill>
  );
};

// ── 5. Shot 3: ShotTitleCard (paper-title-card adapted to Purple Editorial) ──
export const ShotTitleCard: React.FC<{ duration: number }> = ({ duration }) => {
  const frame = useCurrentFrame();
  const words = [
    { text: 'Three' },
    { text: 'safety' },
    { text: 'tiers.' },
    { text: 'Zero', accent: true },
    { text: 'silent' },
    { text: 'overwrites.' },
  ];
  const fadeOut = interpolate(frame, [duration - 8, duration], [1, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{
      backgroundColor: TOKENS.bgDeep,
      backgroundImage: 'radial-gradient(circle at 50% 50%, rgba(126,34,206,0.24) 0%, rgba(13,8,20,0) 70%)',
      justifyContent: 'center', alignItems: 'center', opacity: fadeOut,
    }}>
      <div style={{ maxWidth: 1380, textAlign: 'center', padding: '0 80px' }}>
        <div style={{
          fontFamily: FONT.mono, fontSize: 20, fontWeight: 700, color: TOKENS.fuchsia,
          letterSpacing: '0.2em', marginBottom: 28,
        }}>
          ╔══ HYBRID RISK-TIERED GUARDRAILS ══╗
        </div>
        <div style={{
          display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '18px 26px',
          fontFamily: FONT.sans, fontSize: 88, fontWeight: 800, lineHeight: 1.12, letterSpacing: '-0.025em',
        }}>
          {words.map((w, i) => {
            const delay = 3 + i * 3;
            const t = interpolate(frame, [delay, delay + 13], [0, 1], {
              extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.2, 0.8, 0.2, 1),
            });
            return (
              <span key={i} style={{
                display: 'inline-block', opacity: t,
                transform: `translateY(${(1 - t) * 28}px) scale(${0.92 + 0.08 * t})`,
                filter: `blur(${(1 - t) * 5}px)`,
                color: w.accent ? TOKENS.fuchsia : TOKENS.ink,
                fontStyle: w.accent ? 'italic' : 'normal',
                textShadow: w.accent ? '0 0 36px rgba(232,121,249,0.45)' : undefined,
              }}>
                {w.text}
              </span>
            );
          })}
        </div>
        <div style={{
          fontFamily: FONT.mono, fontSize: 23, color: TOKENS.muted, marginTop: 36,
          letterSpacing: '0.12em',
        }}>
          READ_ONLY AUTO-RUNS · WRITE_SAFE PREVIEWS · _1 COLLISION PROTECTION
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ── 6. Shot 4: ShotCategoryStack (list-stack-press adapted to 5 Categories) ──
const STACK_CUES = [10, 32, 54, 76, 98];
const STACK_DUR = 24;
const FLY_EASE = Easing.bezier(0.45, 0.05, 0.25, 1.12);
const TILTS = [1.8, -1.8, 1.6, -1.6, 1.4];

const CATEGORIES = [
  { folder: 'Documents/', file: 'invoice_march.pdf · meeting_notes.txt', badge: '2 FILES SORTED', color: '#C084FC', y: 175 },
  { folder: 'Images/', file: 'vacation_photo.jpg → Images/vacation_photo.jpg', badge: '1 FILE SORTED', color: '#E879F9', y: 315 },
  { folder: 'Data/', file: 'budget_2026.csv → Data/budget_2026.csv', badge: '1 FILE SORTED', color: '#38BDF8', y: 455 },
  { folder: 'Archives/', file: 'backup_bundle.zip → Archives/backup_bundle.zip', badge: '1 FILE SORTED', color: '#FBBF24', y: 595 },
  { folder: 'organization_report.md', file: 'Collision-safe `_1` verified + SQLite run #12 logged', badge: '[✓] DISK VERIFIED', color: '#4ADE80', y: 735 },
];

const DIGITS = '0123456789';
const ROLL_DUR = 10;
const ROLL_EASE = Easing.bezier(0.25, 0.8, 0.25, 1);
const rollAtStack = (frame: number) => {
  let pos = 0;
  for (const c of STACK_CUES) {
    pos += interpolate(frame, [c + STACK_DUR - 4, c + STACK_DUR - 4 + ROLL_DUR], [0, 1], {
      extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ROLL_EASE,
    });
  }
  return pos;
};

const StackDigitRoll: React.FC<{ pos: number; lineH: number; color: string; blur: number }> = ({ pos, lineH, color, blur }) => (
  <span style={{ display: 'inline-flex', overflow: 'hidden', height: lineH, verticalAlign: 'bottom' }}>
    <span style={{ display: 'inline-block', height: lineH }}>
      <span style={{ display: 'block', transform: `translateY(${-pos * lineH}px)`, filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined }}>
        {(DIGITS + DIGITS).split('').map((d, j) => (
          <span key={j} style={{
            display: 'block', fontFamily: FONT.sans, fontWeight: 800, fontSize: 120, letterSpacing: '-0.04em',
            lineHeight: `${lineH}px`, color, fontVariantNumeric: 'tabular-nums',
          }}>
            {d}
          </span>
        ))}
      </span>
    </span>
  </span>
);

const flyTStack = (i: number, f: number) =>
  interpolate(f, [STACK_CUES[i], STACK_CUES[i] + STACK_DUR], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: FLY_EASE });
const flyYStack = (i: number, f: number) => 560 * (1 - flyTStack(i, f));

export const ShotCategoryStack: React.FC = () => {
  const frame = useCurrentFrame();
  const rollPos = rollAtStack(frame);
  const rollV = Math.abs(velocity(rollAtStack, frame));

  // Anticipation pulse on counter (0->8f)
  const antT = interpolate(frame, [0, 8], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad),
  });
  const counterScale = 0.94 + 0.06 * antT;
  const counterOpacity = 0.25 + 0.75 * antT;

  const stackPress = (settledIndex: number) => {
    let press = 0;
    for (let j = settledIndex + 1; j < STACK_CUES.length; j++) {
      const cue = STACK_CUES[j] + STACK_DUR - 4;
      const p = interpolate(frame, [cue, cue + 4, cue + 10], [0, 8, 0], {
        extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin),
      });
      press = Math.max(press, p);
    }
    return press;
  };

  // Single glaze sweep across settled stack (130->152f)
  const glazeX = interpolate(frame, [130, 152], [-400, 1600], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.45, 0, 0.35, 1),
  });
  const glazeVis = interpolate(frame, [130, 134, 148, 152], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  // Smooth camera vertical follow
  const camY = interpolate(frame, [0, 135], [24, -12], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.35, 0, 0.2, 1),
  });

  return (
    <AbsoluteFill style={{
      backgroundColor: TOKENS.bgDeep,
      backgroundImage: 'radial-gradient(circle at 35% 50%, rgba(147,51,234,0.18) 0%, rgba(13,8,20,0) 68%)',
    }}>
      {/* Left Header */}
      <div style={{ position: 'absolute', top: 48, left: 96 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 18, fontWeight: 700, color: TOKENS.fuchsia, letterSpacing: '0.18em' }}>
          ORGANIZE_BY_CATEGORY · COLLISION-SAFE
        </div>
        <div style={{ fontFamily: FONT.sans, fontSize: 42, fontWeight: 800, color: TOKENS.ink, marginTop: 8 }}>
          Every file sorted &amp; verified on disk
        </div>
      </div>

      {/* Center-Left Card Stack */}
      <div style={{ position: 'absolute', inset: 0, transform: `translateY(${camY}px)` }}>
        {CATEGORIES.map((cat, i) => {
          const cue = STACK_CUES[i];
          const t = flyTStack(i, frame);
          if (t <= 0) return null;
          const settled = t >= 0.999;
          const dy = flyYStack(i, frame) + (settled ? stackPress(i) : 0);
          const rot = TILTS[i] * (1 - t);
          const scale = 1.06 - 0.06 * t;
          const elev = settled ? 4 - stackPress(i) * 0.3 : 4 + 52 * Math.min(1, Math.max(0, 1 - t));
          const vy = settled ? 0 : velocity((f) => flyYStack(i, f), frame);

          // Follow-through highlight bar (lags landing by 3f)
          const hlStart = cue + STACK_DUR + 3;
          const hlGrow = interpolate(frame, [hlStart, hlStart + 10], [0, 1], {
            extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.3, 0, 0.2, 1),
          });

          const card = (
            <div style={{
              position: 'absolute', left: 96, top: cat.y + 18, width: 1180, height: 116,
              transform: `translateY(${dy.toFixed(2)}px) rotate(${rot.toFixed(3)}deg) scale(${scale.toFixed(4)})`,
              transformOrigin: 'center center', borderRadius: 18,
              background: 'linear-gradient(135deg, #1E1136 0%, #140B24 100%)',
              border: `1.5px solid ${alpha(cat.color, 0.55)}`,
              boxShadow: softShadow(elev, { color: '#05020a', strength: 1.4 }),
              overflow: 'hidden',
            }}>
              {/* Left accent bar */}
              <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 10, background: cat.color }} />
              {/* Highlight underline bar */}
              <div style={{
                position: 'absolute', left: 36, bottom: 18, height: 4,
                width: 480 * hlGrow, borderRadius: 2, background: alpha(cat.color, 0.5),
              }} />
              <div style={{
                position: 'absolute', inset: '0 32px 0 36px', display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              }}>
                <div>
                  <div style={{ fontFamily: FONT.sans, fontSize: 30, fontWeight: 800, color: TOKENS.ink }}>
                    {cat.folder}
                  </div>
                  <div style={{ fontFamily: FONT.mono, fontSize: 21, color: TOKENS.muted, marginTop: 6 }}>
                    {cat.file}
                  </div>
                </div>
                <div style={{
                  padding: '10px 20px', borderRadius: 10,
                  background: alpha(cat.color, 0.16), border: `1px solid ${alpha(cat.color, 0.45)}`,
                  fontFamily: FONT.mono, fontSize: 19, fontWeight: 700, color: cat.color,
                }}>
                  {cat.badge}
                </div>
              </div>
              {/* Single glaze sweep across all cards */}
              {glazeVis > 0 && (
                <div style={{
                  position: 'absolute', top: -120, height: 360, left: glazeX - (cat.y * 0.2), width: 320,
                  transform: 'rotate(14deg)', opacity: glazeVis * 0.45,
                  background: 'linear-gradient(90deg, rgba(232,121,249,0), rgba(232,121,249,0.65) 50%, rgba(232,121,249,0))',
                  pointerEvents: 'none',
                }} />
              )}
            </div>
          );

          return Math.abs(vy) > 1 ? (
            <SpeedBlur key={cat.folder} vx={0} vy={vy} amount={0.2} max={12}>{card}</SpeedBlur>
          ) : (
            <React.Fragment key={cat.folder}>{card}</React.Fragment>
          );
        })}
      </div>

      {/* Screen-Space Odometer Counter (Top-Right) */}
      <div style={{
        position: 'absolute', top: 84, right: 96, textAlign: 'right',
        opacity: counterOpacity, transform: `scale(${counterScale})`, transformOrigin: 'top right',
      }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 21, fontWeight: 700, letterSpacing: '0.16em', color: TOKENS.muted }}>
          VERIFIED STEPS
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 6 }}>
          <StackDigitRoll pos={rollPos} lineH={120 * 1.1} color={TOKENS.fuchsia} blur={Math.min(6, rollV * 28)} />
        </div>
        <div style={{ height: 2, background: '#4C1D95', margin: '10px 0 12px auto', width: 240 }} />
        <div style={{ fontFamily: FONT.mono, fontSize: 19, letterSpacing: '0.12em', color: TOKENS.green, fontWeight: 700 }}>
          [✓] 100% DISK VERIFIED
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ── 7. Shot 5: ShotOutroLockup (logo-shrink-wordmark-lockup for MaestrIQ) ──
const OUTRO_DURATION = 135;
const WORDMARK_OUTRO = 'MaestrIQ';
const MOTTO_OUTRO = 'PLAIN-ENGLISH CLARITY · SAFETY GUARDRAILS · STEP-BY-STEP CONFIDENCE';
const ICON = 34;
const WORD_W = 132;
const GAP = 10;
const SHIFT = -(ICON + GAP + WORD_W) / 2 + ICON / 2;
const ROW_LEFT = SHIFT + ICON / 2 + GAP;
const STAGGER = (0.68 - 0.44) / WORDMARK_OUTRO.length;
const DT = 1 / (OUTRO_DURATION - 1);

const arcPath = (cx: number, cy: number, r: number, a0: number, a1: number) => {
  const p = (a: number) => [cx + r * Math.cos((a * Math.PI) / 180), cy + r * Math.sin((a * Math.PI) / 180)];
  const [x0, y0] = p(a0);
  const [x1, y1] = p(a1);
  const large = Math.abs(a1 - a0) > 180 ? 1 : 0;
  return `M${x0.toFixed(2)},${y0.toFixed(2)} A${r},${r} 0 ${large} 1 ${x1.toFixed(2)},${y1.toFixed(2)}`;
};

const Arcs: React.FC<{ a0: number; a1: number; col: string; w: number; blur: number; opacity: number; stroke?: string }> = ({
  a0, a1, col, w, blur, opacity, stroke,
}) => (
  <g opacity={opacity}>
    {[[a0, a1], [a0 + 180, a1 + 180]].map(([b0, b1], i) => (
      <path
        key={i}
        d={arcPath(17, 17, 12, b0, b1)}
        fill="none"
        stroke={stroke ?? col}
        strokeWidth={w}
        strokeLinecap="round"
        style={blur ? { filter: `blur(${blur}px)` } : undefined}
      />
    ))}
  </g>
);

const scaleAtOutro = (t: number) => {
  const k = seg(t, 0.02, 0.28, E.inOutCubic);
  const brake = Math.sin(seg(t, 0.26, 0.37) * Math.PI) * 0.06;
  return lerp(k, 5.4, 1) * (1 + brake);
};
const spinAtOutro = (t: number) => -150 * seg(t, 0.0, 0.3, E.outCubic);

export const ShotOutroLockup: React.FC = () => {
  const frame = useCurrentFrame();
  const t = Math.min(1, Math.max(0, frame / (OUTRO_DURATION - 1)));
  const s = scaleAtOutro(t);
  const spin = spinAtOutro(t);
  const shift = seg(t, 0.34, 0.47, E.inOutCubic) * SHIFT;
  const heal = seg(t, 0.10, 0.28, E.inOutQuad);
  const markIn = seg(t, 0.24, 0.32, E.inOutQuad);
  const ds = Math.abs(scaleAtOutro(t) - scaleAtOutro(Math.max(0, t - DT)));
  const trail = Math.min(1, ds / 0.35);
  const wave = seg(t, 0.28, 0.46, E.outCubic);
  const haloR = lerp(seg(t, 0.02, 0.3, E.inOutCubic), 160, 38);
  const haloA = 0.55 - 0.32 * seg(t, 0.3, 0.5, E.outCubic);

  const icon = (sc: number, rot: number, opacity: number, ghost = false) => (
    <div style={{
      position: 'absolute', left: '50%', top: '46%', width: ICON, height: ICON,
      margin: `${-ICON / 2}px 0 0 ${-ICON / 2}px`,
      transform: `translateX(${shift}px) scale(${sc})`, opacity,
    }}>
      <svg viewBox="0 0 34 34" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', overflow: 'visible', transform: `rotate(${rot}deg)` }}>
        <Arcs a0={-32} a1={122} col="rgba(192,132,252,0.72)" w={6.5} blur={2.5} opacity={1 - heal} />
        {!ghost && (
          <Arcs a0={-32} a1={122} col="#f3e8ff" w={3.4} blur={0} opacity={(1 - heal * 0.75) * (1 - markIn)} stroke={heal > 0.5 ? '#fff' : '#f3e8ff'} />
        )}
        {!ghost && <circle cx={17} cy={17} r={12} fill="none" stroke="#fff" strokeWidth={5} opacity={heal * (1 - markIn)} />}
      </svg>
      {/* MaestrIQ [✓]_ Terminal Badge Mark */}
      {!ghost && markIn > 0 && (
        <div style={{
          position: 'absolute', inset: 0, borderRadius: 8,
          background: 'linear-gradient(135deg, #9333EA 0%, #581C87 100%)',
          border: '1.5px solid #E879F9',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: FONT.mono, fontSize: 13, fontWeight: 800, color: '#FAF5FF',
          opacity: markIn,
        }}>
          [✓]
        </div>
      )}
    </div>
  );

  return (
    <AbsoluteFill>
      <DesignStage bg="#090510" raster="zoom">
        <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
          <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, #150C24 0%, #0D0814 60%, #07040C 100%)' }} />
          <div style={{
            position: 'absolute', left: `calc(50% + ${shift}px - ${haloR}px)`, top: `calc(46% - ${haloR}px)`,
            width: haloR * 2, height: haloR * 2, borderRadius: '50%', opacity: haloA,
            background: 'radial-gradient(circle, rgba(168,85,247,0.48) 0%, rgba(168,85,247,0.14) 38%, rgba(168,85,247,0) 70%)',
          }} />
          {wave > 0 && wave < 1 && (
            <div style={{
              position: 'absolute',
              left: `calc(50% - ${lerp(wave, 16, 75)}px)`, top: `calc(46% - ${lerp(wave, 16, 75)}px)`,
              width: lerp(wave, 32, 150), height: lerp(wave, 32, 150), borderRadius: '50%',
              border: `${lerp(wave, 1.0, 0.25)}px solid rgba(232,121,249,${(0.6 * (1 - wave)).toFixed(3)})`,
              boxShadow: `0 0 ${lerp(wave, 4, 12)}px rgba(168,85,247,${(0.5 * (1 - wave)).toFixed(3)})`,
            }} />
          )}
          {trail > 0.02 && icon(scaleAtOutro(Math.max(0, t - 2 * DT)), spinAtOutro(Math.max(0, t - 2 * DT)), 0.16 * trail, true)}
          {trail > 0.02 && icon(scaleAtOutro(Math.max(0, t - DT)), spinAtOutro(Math.max(0, t - DT)), 0.3 * trail, true)}
          {icon(s, spin, 1)}

          {/* Staggered Wordmark */}
          <div style={{
            position: 'absolute', left: `calc(50% + ${ROW_LEFT}px)`, top: '46%',
            height: ICON, marginTop: -ICON / 2, display: 'flex', alignItems: 'center',
          }}>
            {[...WORDMARK_OUTRO].map((ch, i) => {
              const lk = seg(t, 0.44 + i * STAGGER, 0.44 + i * STAGGER + 0.10, E.outCubic);
              return (
                <span key={i} style={{
                  color: i >= 6 ? TOKENS.fuchsia : TOKENS.ink,
                  font: `800 28px/1 ${FONT.sans}`,
                  letterSpacing: 0.4, whiteSpace: 'pre', opacity: lk,
                  transform: `translateX(${lerp(lk, 8, 0)}px)`,
                  filter: lk < 0.999 ? `blur(${lerp(lk, 2.5, 0).toFixed(2)}px)` : undefined,
                  textShadow: '0 0 14px rgba(192,132,252,0.25)',
                }}>
                  {ch}
                </span>
              );
            })}
          </div>

          {/* Motto & CLI install pill */}
          <div style={{
            position: 'absolute', left: 0, right: 0, top: 'calc(46% + 32px)',
            textAlign: 'center', color: TOKENS.muted, font: `700 8.5px/1 ${FONT.mono}`,
            letterSpacing: 1.8, opacity: seg(t, 0.68, 0.80, E.outQuad),
            transform: `translateY(${lerp(seg(t, 0.68, 0.82, E.outCubic), 4, 0)}px)`,
          }}>
            {MOTTO_OUTRO}
          </div>
          <div style={{
            position: 'absolute', left: 0, right: 0, top: 'calc(46% + 52px)',
            display: 'flex', justifyContent: 'center',
            opacity: seg(t, 0.74, 0.86, E.outQuad),
          }}>
            <div style={{
              padding: '4px 12px', borderRadius: 6, background: '#1F1235', border: '0.8px solid #7E22CE',
              fontFamily: FONT.mono, fontSize: 8.5, fontWeight: 700, color: TOKENS.green, letterSpacing: 0.8,
            }}>
              $ agent demo --yes   ·   github.com/alexxhchen-nu/MaestrIQ
            </div>
          </div>
        </div>
      </DesignStage>
      <Vignette strength={0.55} inner={0.4} color="#000000" />
      <Grain opacity={0.06} blend="soft-light" />
    </AbsoluteFill>
  );
};

// ── 8. Captions, FlashCuts & Sound Design (Relative to MAESTRIQ_SHOTS) ──────
export const CAPTIONS = [
  { from: MAESTRIQ_SHOTS.terminal.from + 12, duration: 55, text: 'STATION 01 · ZERO-CONFIG OFFLINE SCAN (READ_ONLY)' },
  { from: MAESTRIQ_SHOTS.terminal.from + 98, duration: 55, text: 'STATION 02 · DRY-RUN SAFETY PREVIEW & _1 DUPLICATE GUARD' },
  { from: MAESTRIQ_SHOTS.terminal.from + 186, duration: 52, text: 'STATION 03 · INDEPENDENT DISK VERIFIER & SQLITE AUDIT' },
  { from: MAESTRIQ_SHOTS.stack.from + 16, duration: 150, text: 'DOCUMENTS · IMAGES · DATA · ARCHIVES · ORGANIZATION_REPORT.MD' },
] as const;

export const FLASH_CUTS = [
  MAESTRIQ_SHOTS.terminal.from,
  MAESTRIQ_SHOTS.stack.from,
  MAESTRIQ_SHOTS.outro.from,
];

export const SFX: { from: number; src: string; volume: number }[] = [
  // Shot 1: Brand Open
  { from: MAESTRIQ_SHOTS.open.from + 10, src: 'transition-soft.mp3', volume: 0.42 },
  { from: MAESTRIQ_SHOTS.open.from + 30, src: 'keyboard.mp3', volume: 0.32 },
  { from: MAESTRIQ_SHOTS.open.from + 96, src: 'whoosh-fast.mp3', volume: 0.45 },
  // Shot 2: Terminal 3D Flyover
  { from: MAESTRIQ_SHOTS.terminal.from + 8, src: 'keyboard.mp3', volume: 0.35 },
  { from: MAESTRIQ_SHOTS.terminal.from + 62, src: 'whoosh-big.mp3', volume: 0.5 },
  { from: MAESTRIQ_SHOTS.terminal.from + 94, src: 'keyboard.mp3', volume: 0.35 },
  { from: MAESTRIQ_SHOTS.terminal.from + 152, src: 'whoosh-big.mp3', volume: 0.5 },
  { from: MAESTRIQ_SHOTS.terminal.from + 184, src: 'keyboard.mp3', volume: 0.35 },
  { from: MAESTRIQ_SHOTS.terminal.from + 215, src: 'sparkle.mp3', volume: 0.38 },
  // Shot 3: Title Card
  { from: MAESTRIQ_SHOTS.title1.from, src: 'swoosh-quick.mp3', volume: 0.42 },
  // Shot 4: Category Stack Press
  { from: MAESTRIQ_SHOTS.stack.from + 4, src: 'transition-soft.mp3', volume: 0.42 },
  { from: MAESTRIQ_SHOTS.stack.from + 34, src: 'pop.mp3', volume: 0.38 },
  { from: MAESTRIQ_SHOTS.stack.from + 56, src: 'pop.mp3', volume: 0.35 },
  { from: MAESTRIQ_SHOTS.stack.from + 78, src: 'pop.mp3', volume: 0.32 },
  { from: MAESTRIQ_SHOTS.stack.from + 100, src: 'pop.mp3', volume: 0.29 },
  { from: MAESTRIQ_SHOTS.stack.from + 122, src: 'click-camera.mp3', volume: 0.48 },
  // Shot 5: Outro Lockup (riser -> impact -> sparkle)
  { from: MAESTRIQ_SHOTS.outro.from + 4, src: 'riser-cine.mp3', volume: 0.48 },
  { from: MAESTRIQ_SHOTS.outro.from + 38, src: 'impact-cine.mp3', volume: 0.55 },
  { from: MAESTRIQ_SHOTS.outro.from + 64, src: 'sparkle.mp3', volume: 0.35 },
];

export const sfxDuration = (s: { from: number; src: string }) =>
  s.src === 'keyboard.mp3' ? 24 : 90;

const BottomCaption: React.FC<{ text: string; duration: number }> = ({ text, duration }) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [0, 8, duration - 8, duration], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, bottom: 44, display: 'flex', justifyContent: 'center',
      opacity: op, pointerEvents: 'none',
    }}>
      <div style={{
        padding: '10px 24px', borderRadius: 999,
        background: 'rgba(19, 10, 33, 0.86)', border: '1px solid rgba(192, 132, 252, 0.35)',
        fontFamily: FONT.mono, fontSize: 18, fontWeight: 700, color: TOKENS.muted, letterSpacing: '0.14em',
        boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
      }}>
        {text}
      </div>
    </div>
  );
};

const PurpleFlashCut: React.FC<{ duration: number }> = ({ duration }) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [0, duration / 2, duration], [0, 0.32, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill style={{
      background: 'radial-gradient(circle, rgba(232,121,249,0.85) 0%, rgba(147,51,234,0.4) 60%, rgba(13,8,20,0) 100%)',
      opacity: op, mixBlendMode: 'screen', pointerEvents: 'none',
    }} />
  );
};

// ── 9. Master Composition Component ─────────────────────────────────────────
export const MaestrIQPromo: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: TOKENS.bgDeep }}>
      {bgm && (
        <Audio
          src={staticFile('audio/bgm.mp3')}
          volume={(f) =>
            interpolate(f, [0, 25, MAESTRIQ_TOTAL - 45, MAESTRIQ_TOTAL], [0, 0.22, 0.22, 0], {
              extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
            })
          }
        />
      )}
      {SFX.map((s, i) => (
        <Sequence key={`sfx-${i}`} from={s.from} durationInFrames={sfxDuration(s)}>
          <Audio src={staticFile(`audio/${s.src}`)} volume={s.volume} />
        </Sequence>
      ))}

      <Sequence from={MAESTRIQ_SHOTS.open.from} durationInFrames={MAESTRIQ_SHOTS.open.duration}>
        <ShotBrandOpen />
      </Sequence>
      <Sequence from={MAESTRIQ_SHOTS.terminal.from} durationInFrames={MAESTRIQ_SHOTS.terminal.duration}>
        <ShotTerminal3D />
      </Sequence>
      <Sequence from={MAESTRIQ_SHOTS.title1.from} durationInFrames={MAESTRIQ_SHOTS.title1.duration}>
        <ShotTitleCard duration={MAESTRIQ_SHOTS.title1.duration} />
      </Sequence>
      <Sequence from={MAESTRIQ_SHOTS.stack.from} durationInFrames={MAESTRIQ_SHOTS.stack.duration}>
        <ShotCategoryStack />
      </Sequence>
      <Sequence from={MAESTRIQ_SHOTS.outro.from} durationInFrames={MAESTRIQ_SHOTS.outro.duration}>
        <ShotOutroLockup />
      </Sequence>

      {CAPTIONS.map((c) => (
        <Sequence key={c.from} from={c.from} durationInFrames={c.duration}>
          <BottomCaption text={c.text} duration={c.duration} />
        </Sequence>
      ))}

      {FLASH_CUTS.map((cut) => (
        <Sequence key={cut} from={cut - 5} durationInFrames={10}>
          <PurpleFlashCut duration={10} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
