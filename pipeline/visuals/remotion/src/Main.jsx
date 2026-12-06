import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, spring} from 'remotion';
import {Cat, Emote} from './Cat.jsx';
import {Kitchen, Bowl, Tree} from './Kitchen.jsx';

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const FONT = '"Arial Black", "DejaVu Sans", "Liberation Sans", sans-serif';

// Bowl food level over time from fx events [{t, key, value}] (eases over 0.5 s, like the Pillow engine).
const bowlAt = (fx, t, key = 'bowl') => {
  const ev = fx.filter((e) => e.key === key).sort((a, b) => a.t - b.t);
  if (!ev.length) return {level: 1, shake: 0};
  let value = ev[0].t < 0.05 ? ev[0].value : 1, old = value, shake = 0;
  for (const e of ev) {
    if (t < e.t) break;
    value = old + (e.value - old) * clamp((t - e.t) / 0.5);
    old = e.value;
    if (t - e.t < 0.5) shake = 1;
  }
  return {level: value, shake};
};

const Captions = ({chunks, t, fps, W, H, theme, colors}) => {
  const idx = chunks.reduce((r, c, i) => (c.start <= t ? i : r), -1);
  if (idx < 0) return null;
  const c = chunks[idx];
  const since = t - c.start;
  const pop = spring({frame: since * fps, fps, config: {damping: 11, stiffness: 220}});
  const who = colors[c.who] || '#' + theme.accent;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: H * theme.captionPct / 100, transform: `translateY(-50%) scale(${0.82 + 0.18 * pop})`, opacity: clamp(since / 0.08),
      display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${theme.fontSize * 0.28}px`, fontFamily: FONT, fontWeight: 900, fontSize: theme.fontSize, lineHeight: 1.18, textAlign: 'center'}}>
      {c.words.map((w, i) => {
        const on = t >= w.start;
        const k = on ? spring({frame: (t - w.start) * fps, fps, config: {damping: 9, stiffness: 260}}) : 0;
        return (
          <span key={i} style={{color: on ? who : '#' + theme.fg, opacity: on ? 1 : 0.55, display: 'inline-block', transform: `scale(${1 + 0.14 * Math.sin(Math.PI * clamp((t - w.start) / 0.25)) * (on ? 1 : 0)}) translateY(${(1 - k) * 10}px)`,
            WebkitTextStroke: `${theme.fontSize * 0.09}px #1a0f0a`, paintOrder: 'stroke fill', textShadow: '0 6px 0 rgba(0,0,0,.45)'}}>{w.w}</span>
        );
      })}
    </div>
  );
};

export const Main = (p) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = frame / fps;
  const theme = p.theme;
  const colors = Object.fromEntries(p.names.map((n) => [n, '#' + (p.cast[n].caption || theme.accent)]));
  const counterY = H * 0.615, floorY = H * 0.745;

  const speakerAt = (x) => {
    const i = p.chunks.reduce((r, c, k) => (c.start <= x ? k : r), -1);
    return i < 0 ? null : p.chunks[i];
  };
  const cur = speakerAt(t);
  const n = p.names.length;
  const catScale = n <= 2 ? 1.5 : 1.22;
  const xs = p.names.map((_, i) => (n <= 2 ? W * ((i + 1) / (n + 1)) : W * (0.2 + 0.3 * i)));
  const feet = H * 0.93;

  // camera: slow push-in, a punch on emotes and a shake on thuds
  const punch = p.emotes.reduce((m, e) => Math.max(m, t >= e.t ? Math.exp(-(t - e.t) * 4.5) * clamp((t - e.t) / 0.05) : 0), 0);
  const thud = p.sfx.filter((s) => s.name === 'thud').reduce((m, s) => Math.max(m, t >= s.t ? Math.exp(-(t - s.t) * 7) : 0), 0);
  const zoom = 1 + (t / (p.frames / fps)) * 0.035 + punch * 0.035;
  const camX = Math.sin(t * 55) * 9 * thud, camY = Math.cos(t * 61) * 9 * thud;
  const bowl = bowlAt(p.fx, t);
  const hasTree = p.fx.some((e) => e.key === 'tree');
  const hasBowl = p.fx.some((e) => e.key === 'bowl') || !hasTree;
  const tree = bowlAt(p.fx, t, 'tree');
  const level = p.levels[Math.min(frame, p.levels.length - 1)] || 0;

  return (
    <AbsoluteFill style={{background: '#' + theme.bg}}>
      <AbsoluteFill style={{transform: `translate(${camX}px ${camY}px) scale(${zoom})`, transformOrigin: '50% 70%'}}>
        {p.scene === 'kitchen' ? (
          <Kitchen width={W} height={H} t={t} counterY={counterY} floorY={floorY}/>
        ) : (
          <AbsoluteFill style={{background: `linear-gradient(${160 + Math.sin(t * theme.motion * 6) * 20}deg, #${theme.bg}, #${theme.bg2}, #${theme.bg})`}}/>
        )}
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
          {p.scene === 'kitchen' && hasBowl && <Bowl cx={W / 2} base={counterY - 26} level={bowl.level} shake={bowl.shake} t={t}/>}
          {p.scene === 'kitchen' && hasTree && <Tree cx={W / 2} base={counterY - 26} level={tree.level} wobble={tree.shake} t={t}/>}
          {p.names.map((name, i) => {
            const mine = p.chunks.filter((c) => c.who === name && c.start <= t).pop();
            const other = p.chunks.filter((c) => c.who && c.who !== name && c.start <= t).pop();
            const speaking = !!cur && cur.who === name && t <= cur.end + 0.05;
            const since = mine ? t - mine.start : 9;
            const heard = other && (!mine || other.start > mine.start) ? t - other.start : 9;
            const spk = cur && cur.who && cur.who !== name ? p.names.indexOf(cur.who) : -1;
            const lookX = spk >= 0 ? Math.sign(spk - i) : 0;
            const em = p.emotes.find((e) => e.who === name && t - e.t >= 0 && t - e.t <= 1.1);
            const wide = !!em && t - em.t < 0.9;
            return (
              <g key={name}>
                <Cat name={name} spec={p.cast[name]} x={xs[i]} y={feet} scale={catScale}
                  ctx={{t, fps, level: speaking ? level : 0, speaking, since, heard, lookX, wide}}/>
                {em && <Emote glyph={em.glyph} since={t - em.t} x={xs[i]} y={feet - 520 * catScale - 20}/>}
              </g>
            );
          })}
        </svg>
      </AbsoluteFill>
      <Captions chunks={p.chunks} t={t} fps={fps} W={W} H={H} theme={theme} colors={colors}/>
      {theme.bar && <div style={{position: 'absolute', left: 0, bottom: 0, height: 14, width: `${(frame / p.frames) * 100}%`, background: '#' + theme.accent, opacity: 0.9}}/>}
    </AbsoluteFill>
  );
};
