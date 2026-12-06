import React from 'react';
import {spring} from 'remotion';

const hex = (h) => '#' + h;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// One cat, drawn in a 400x520 box (feet at the bottom centre). Animation is driven by `ctx`:
//   t (seconds), fps, level (0..1 loudness), speaking, since (s since this cat's line began),
//   heard (s since another cat began a line), lookX (-1..1, towards the speaker), emote.
export const Cat = ({name, spec, ctx, x, y, scale}) => {
  const {t, fps, level, speaking, since, heard, lookX, wide} = ctx;
  const phase = name.length * 1.7;
  const rim = hex(spec.rim);
  const sw = 7;
  const bob = Math.sin(t * 2.2 + phase) * 4;
  // hop + squash when a line starts, small hop when someone else's line starts
  const hop = since < 0.4 ? -34 * Math.sin(Math.PI * clamp(since / 0.4)) : 0;
  const hop2 = heard < 0.3 ? -12 * Math.sin(Math.PI * clamp(heard / 0.3)) : 0;
  const pop = spring({frame: Math.max(0, since) * fps, fps, config: {damping: 7, stiffness: 160}});
  const squash = since < 1.2 ? (1 - pop) * 0.07 : 0;
  const tilt = (speaking ? Math.sin(t * 5 + phase) * 3 : 0) + lookX * 4 + (heard < 0.5 ? Math.sin(heard * 14) * 3 * (1 - heard * 2) : 0);
  const open = speaking ? clamp(level * 1.25) : 0;
  const blinkT = (t * 0.45 + phase * 0.31) % 1;
  const blink = blinkT > 0.94 ? Math.sin(((blinkT - 0.94) / 0.06) * Math.PI) : 0;
  const tail = Math.sin(t * 3 + phase) * 16 + (speaking ? 6 : 0);
  const ear = Math.sin(t * 7 + phase * 3) > 0.96 ? -10 : 0;
  const bodyRx = 70 + spec.body * 85;
  const gesture = speaking ? Math.sin(t * 9 + phase) * 0.5 + 0.5 : 0;
  const armUp = speaking ? 0.35 + gesture * 0.65 : wide ? 0.8 : 0;
  const eyeDx = lookX * 7, eyeRy = (wide ? 33 : 28) * (1 - blink * 0.95);
  const acc = spec.accessories || [];
  const brow = (side) => {
    const kind = spec.brows;
    const l = side === 'l';
    let rot = 0, lift = 0;
    if (kind === 'worried') rot = l ? -14 : 14;
    else if (kind === 'soft') rot = l ? -6 : 6;
    else if (kind === 'skeptic') { rot = l ? -6 : -12; lift = l ? -12 : 2; }
    if (wide) { rot = l ? -8 : 8; lift = -8; }
    const cx = (l ? 148 : 252) + eyeDx * 0.6, cy = 190 + lift;
    return <line key={side} x1={cx - 26} y1={cy} x2={cx + 26} y2={cy} transform={`rotate(${rot} ${cx} ${cy})`} stroke={hex(spec.brow_color)} strokeWidth="9" strokeLinecap="round"/>;
  };
  const eye = (cx, id) => (
    <g key={id}>
      <clipPath id={`${name}-${id}`}><ellipse cx={cx} cy={238} rx={31} ry={eyeRy}/></clipPath>
      <ellipse cx={cx} cy={238} rx={31} ry={eyeRy} fill="#fffdf4" stroke={rim} strokeWidth="5"/>
      <g clipPath={`url(#${name}-${id})`}>
        <ellipse cx={cx + eyeDx} cy={238} rx={21} ry={eyeRy} fill={hex(spec.iris)}/>
        <ellipse cx={cx + eyeDx} cy={238} rx={wide ? 7 : 5} ry={eyeRy - 2} fill="#1b1410"/>
        <circle cx={cx + eyeDx - 7} cy={226} r="6" fill="#fff" opacity=".9"/>
      </g>
    </g>
  );
  const arm = (side) => {
    const s = side === 'l' ? -1 : 1;
    const sx = 200 + s * (bodyRx - 22), sy = 400;
    const hx = sx + s * (26 - armUp * 22), hy = 470 - armUp * (side === 'l' ? 120 : 150);
    return (
      <g key={side}>
        <path d={`M${sx} ${sy} Q${sx + s * 48} ${(sy + hy) / 2 + 20} ${hx} ${hy}`} stroke={hex(spec.skin)} strokeWidth="38" strokeLinecap="round" fill="none"/>
        <circle cx={hx} cy={hy} r="24" fill={hex(spec.skin)} stroke={rim} strokeWidth={sw - 2}/>
        <path d={`M${hx - 8} ${hy + 4} v10 M${hx + 4} ${hy + 6} v10`} stroke={rim} strokeWidth="3" opacity=".5"/>
      </g>
    );
  };
  const whisk = (s) => [0, 1, 2].map((k) => (
    <path key={`${s}${k}`} d={`M${200 + s * 40} ${300 + k * 8} q${s * 50} ${-10 + k * 14} ${s * 96} ${-18 + k * 24}`} stroke="#fff" strokeOpacity=".85" strokeWidth="3.5" fill="none" strokeLinecap="round"/>
  ));

  return (
    <g transform={`translate(${x} ${y}) scale(${scale}) translate(-200 -520)`}>
      <ellipse cx="200" cy="514" rx={bodyRx + 30} ry="16" fill="#000" opacity=".28"/>
      <g transform={`translate(0 ${bob + hop + hop2}) rotate(0 200 520) translate(200 520) scale(${1 + squash * -0.5} ${1 + squash}) translate(-200 -520)`}>
        {acc.includes('tail') && (
          <g transform={`rotate(${tail} ${200 + bodyRx - 20} 470)`}>
            <path d={`M${200 + bodyRx - 20} 470 C${200 + bodyRx + 70} 470 ${200 + bodyRx + 80} 330 ${200 + bodyRx + 30} 300`} stroke={rim} strokeWidth="46" strokeLinecap="round" fill="none"/>
            <path d={`M${200 + bodyRx - 20} 470 C${200 + bodyRx + 70} 470 ${200 + bodyRx + 80} 330 ${200 + bodyRx + 30} 300`} stroke={hex(spec.skin)} strokeWidth="34" strokeLinecap="round" fill="none"/>
          </g>
        )}
        {/* body */}
        <path d={`M${200 - bodyRx} 505 C${200 - bodyRx} 380 ${200 - bodyRx + 30} 340 200 340 C${200 + bodyRx - 30} 340 ${200 + bodyRx} 380 ${200 + bodyRx} 505 Z`} fill={hex(spec.body_color)} stroke={rim} strokeWidth={sw} strokeLinejoin="round"/>
        <ellipse cx="200" cy="450" rx={bodyRx * 0.5} ry="52" fill={hex(spec.muzzle)} opacity=".35"/>
        {arm('l')}{arm('r')}
        {/* head group */}
        <g transform={`rotate(${tilt} 200 340) translate(0 ${-squash * 40})`}>
          {acc.includes('collar') && <path d="M135 335 Q200 372 265 335" stroke={hex(spec.collar)} strokeWidth="18" fill="none" strokeLinecap="round"/>}
          {/* ears */}
          <g transform={`rotate(${ear} 110 150)`}>
            <path d="M82 190 L88 50 L182 130 Z" fill={hex(spec.skin)} stroke={rim} strokeWidth={sw} strokeLinejoin="round"/>
            <path d="M100 160 L102 88 L152 130 Z" fill={hex(spec.inner_ear)}/>
          </g>
          <g>
            <path d="M318 190 L312 50 L218 130 Z" fill={hex(spec.skin)} stroke={rim} strokeWidth={sw} strokeLinejoin="round"/>
            <path d="M300 160 L298 88 L248 130 Z" fill={hex(spec.inner_ear)}/>
          </g>
          <ellipse cx="200" cy="245" rx="138" ry="118" fill={hex(spec.skin)} stroke={rim} strokeWidth={sw}/>
          {acc.includes('stripes') && [-34, 0, 34].map((o) => <path key={o} d={`M${200 + o} 135 l${o * 0.15} 38`} stroke={hex(spec.hair_color)} strokeWidth="11" strokeLinecap="round"/>)}
          {acc.includes('patch') && <path d="M200 135 C262 128 292 170 288 215 C262 205 232 180 200 135Z" fill={hex(spec.patch_color)} opacity=".95"/>}
          <g transform={`translate(${eyeDx * 0.5} 0)`}>
            <ellipse cx="200" cy="300" rx="64" ry="46" fill={hex(spec.muzzle)}/>
            {eye(148, 'l')}{eye(252, 'r')}
            {brow('l')}{brow('r')}
            {acc.includes('glasses') && (
              <g stroke={rim} strokeWidth="6" fill="#fff" fillOpacity=".12">
                <circle cx="148" cy="238" r="42"/><circle cx="252" cy="238" r="42"/><path d="M190 238 h20" fill="none"/>
              </g>
            )}
            <path d="M184 283 h32 l-16 17 z" fill="#e8857f" stroke={rim} strokeWidth="3.5" strokeLinejoin="round"/>
            {open < 0.08 ? (
              <path d="M200 300 v10 M200 310 Q184 326 166 312 M200 310 Q216 326 234 312" stroke={rim} strokeWidth="5" fill="none" strokeLinecap="round"/>
            ) : (
              <g>
                <path d={`M170 310 Q200 ${316 + open * 44} 230 310 Q200 ${306} 170 310 Z`} fill="#4a1a1a" stroke={rim} strokeWidth="5" strokeLinejoin="round"/>
                <ellipse cx="200" cy={316 + open * 24} rx={14} ry={Math.max(2, open * 10)} fill="#e8857f"/>
              </g>
            )}
            {acc.includes('whiskers') && <>{whisk(-1)}{whisk(1)}</>}
          </g>
          {/* cheek blush */}
          <ellipse cx="108" cy="290" rx="20" ry="11" fill="#ff8aa0" opacity=".28"/>
          <ellipse cx="292" cy="290" rx="20" ry="11" fill="#ff8aa0" opacity=".28"/>
        </g>
      </g>
    </g>
  );
};

export const Emote = ({glyph, since, x, y}) => {
  if (since < 0 || since > 1.1) return null;
  const k = clamp(since / 0.14);
  const s = (1.2 - 0.2 * k) * k;
  const a = since < 0.8 ? 1 : (1.1 - since) / 0.3;
  const bad = glyph === '!' || glyph === '!?';
  return (
    <g transform={`translate(${x} ${y - since * 14}) scale(${s})`} opacity={a}>
      <path d="M-18 44 L18 44 L0 78 Z" fill="#fff" stroke="#2b1d1d" strokeWidth="6" strokeLinejoin="round"/>
      <circle r="62" fill="#fff" stroke="#2b1d1d" strokeWidth="7"/>
      <rect x="-20" y="38" width="40" height="10" fill="#fff"/>
      <text textAnchor="middle" dominantBaseline="central" y="4" fontSize="86" fontWeight="900" fontFamily="Arial Black, DejaVu Sans, sans-serif" fill={bad ? '#d62d2d' : '#2b1d1d'}>{glyph}</text>
    </g>
  );
};
