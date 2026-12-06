import React from 'react';

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// Night-time kitchen: wall, window with moon, clock, picture, counter, floor, pendant lamp.
export const Kitchen = ({width: W, height: H, t, counterY, floorY}) => {
  const cx = W * 0.78, cy = H * 0.17;
  const hh = (t / 60) * 360, mm = (t * 6) % 360;
  const sway = Math.sin(t * 1.3) * 2.2;
  const wx0 = W * 0.07, wy0 = H * 0.09, wx1 = W * 0.4, wy1 = H * 0.29;
  const planks = [];
  for (let y = floorY, r = 0; y < H; y += 120, r++) {
    planks.push(<line key={`h${y}`} x1="0" x2={W} y1={y} y2={y} stroke="#5c3e28" strokeWidth="4"/>);
    for (let x = -(r % 2) * 160; x < W; x += 320) planks.push(<line key={`v${y}-${x}`} x1={x} x2={x} y1={y} y2={y + 120} stroke="#624229" strokeWidth="3"/>);
  }
  const stars = Array.from({length: 26}, (_, i) => {
    const a = Math.sin(i * 91.7) * 0.5 + 0.5, b = Math.sin(i * 47.3 + 2) * 0.5 + 0.5;
    const tw = 0.55 + 0.45 * Math.sin(t * 2 + i);
    return <circle key={i} cx={wx0 + 8 + a * (wx1 - wx0 - 16)} cy={wy0 + 8 + b * (wy1 - wy0 - 16)} r="2.6" fill="#fffadc" opacity={tw}/>;
  });
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1b2b3a"/><stop offset="1" stopColor="#406370"/></linearGradient>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0e1430"/><stop offset="1" stopColor="#283460"/></linearGradient>
        <radialGradient id="glow" cx="50%" cy="0%" r="70%"><stop offset="0" stopColor="#ffbe6e" stopOpacity=".45"/><stop offset="1" stopColor="#ffbe6e" stopOpacity="0"/></radialGradient>
        <radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset=".6" stopColor="#000" stopOpacity="0"/><stop offset="1" stopColor="#000" stopOpacity=".62"/></radialGradient>
        <clipPath id="win"><rect x={wx0} y={wy0} width={wx1 - wx0} height={wy1 - wy0}/></clipPath>
      </defs>
      <rect width={W} height={H} fill="#6b4a33"/>
      <rect width={W} height={counterY + 30} fill="url(#wall)"/>
      {/* window */}
      <rect x={wx0 - 14} y={wy0 - 14} width={wx1 - wx0 + 28} height={wy1 - wy0 + 28} rx="10" fill="#ece0c8"/>
      <rect x={wx0} y={wy0} width={wx1 - wx0} height={wy1 - wy0} fill="url(#sky)"/>
      <g clipPath="url(#win)">
        {stars}
        <circle cx={wx0 + (wx1 - wx0) * 0.72} cy={wy0 + (wy1 - wy0) * 0.35} r="46" fill="#faf4d6"/>
        <circle cx={wx0 + (wx1 - wx0) * 0.72 + 22} cy={wy0 + (wy1 - wy0) * 0.35 - 12} r="42" fill="#18204a"/>
      </g>
      <line x1={(wx0 + wx1) / 2} x2={(wx0 + wx1) / 2} y1={wy0} y2={wy1} stroke="#ece0c8" strokeWidth="12"/>
      <line x1={wx0} x2={wx1} y1={(wy0 + wy1) / 2} y2={(wy0 + wy1) / 2} stroke="#ece0c8" strokeWidth="12"/>
      <path d={`M${wx0 - 14} ${wy0 - 30} h96 l-22 ${wy1 - wy0 + 90} h-74 z`} fill="#c45462"/>
      <path d={`M${wx1 + 14} ${wy0 - 30} h-96 l22 ${wy1 - wy0 + 90} h74 z`} fill="#c45462"/>
      {/* clock */}
      <circle cx={cx} cy={cy} r="88" fill="#ece0c8"/><circle cx={cx} cy={cy} r="78" fill="#faf8f0"/>
      {Array.from({length: 12}, (_, k) => <line key={k} x1={cx + Math.sin(k * Math.PI / 6) * 62} y1={cy - Math.cos(k * Math.PI / 6) * 62} x2={cx + Math.sin(k * Math.PI / 6) * 72} y2={cy - Math.cos(k * Math.PI / 6) * 72} stroke="#3c3228" strokeWidth="4"/>)}
      <line x1={cx} y1={cy} x2={cx} y2={cy - 40} transform={`rotate(${hh + 40} ${cx} ${cy})`} stroke="#281e1e" strokeWidth="8" strokeLinecap="round"/>
      <line x1={cx} y1={cy} x2={cx} y2={cy - 58} transform={`rotate(${mm} ${cx} ${cy})`} stroke="#281e1e" strokeWidth="5" strokeLinecap="round"/>
      <circle cx={cx} cy={cy} r="7" fill="#281e1e"/>
      {/* fish picture */}
      <rect x={W * 0.6 - 12} y={H * 0.3 - 12} width={W * 0.26 + 24} height={H * 0.1 + 24} fill="#96683f"/>
      <rect x={W * 0.6} y={H * 0.3} width={W * 0.26} height={H * 0.1} fill="#6eaac8"/>
      <g transform={`translate(${W * 0.73} ${H * 0.35 + Math.sin(t * 2) * 4})`}>
        <ellipse rx="50" ry="25" fill="#f09646"/><path d="M36 0 L78 -28 L78 28 Z" fill="#f09646"/><circle cx="-30" cy="-4" r="6" fill="#1e1e1e"/>
      </g>
      {/* counter + cabinets */}
      <rect y={counterY} width={W} height={floorY - counterY} fill="#96683f"/>
      {[0, 1, 2].map((i) => <g key={i}>
        <rect x={W * (0.04 + i * 0.32)} y={counterY + 40} width={W * 0.28} height={floorY - counterY - 70} rx="14" fill="#855b36" stroke="#704c2c" strokeWidth="5"/>
        <circle cx={W * (0.04 + i * 0.32) + W * 0.14} cy={counterY + 82} r="11" fill="#ecc878"/>
      </g>)}
      <rect y={counterY - 26} width={W} height="34" fill="#c49662"/><rect y={counterY + 8} width={W} height="12" fill="#704c2c"/>
      <rect y={floorY} width={W} height={H - floorY} fill="#785438"/>
      {planks}
      <rect y={floorY - 6} width={W} height="16" fill="#ece0c8"/>
      {/* lamp */}
      <g transform={`rotate(${sway} ${W / 2} 0)`}>
        <line x1={W / 2} x2={W / 2} y1="0" y2={H * 0.075} stroke="#1e1814" strokeWidth="5"/>
        <path d={`M${W / 2 - 70} ${H * 0.12} H${W / 2 + 70} L${W / 2 + 26} ${H * 0.075} H${W / 2 - 26} Z`} fill="#e8a03c"/>
        <ellipse cx={W / 2} cy={H * 0.122} rx="34" ry="9" fill="#ffecaa"/>
      </g>
      <rect width={W} height={H * 0.6} fill="url(#glow)"/>
      <rect width={W} height={H} fill="url(#vig)"/>
    </svg>
  );
};

export const Bowl = ({cx, base, level, shake, t}) => {
  const lv = clamp(level);
  const x = cx + Math.sin(t * 40) * 5 * shake;
  const kib = [];
  const n = Math.round(70 * lv);
  for (let i = 0; i < n; i++) {
    const ang = (i * 2.399) % (Math.PI * 2), rad = Math.sqrt((i + 0.5) / 70);
    kib.push(<ellipse key={i} cx={x + Math.cos(ang) * 138 * rad} cy={base - 112 + Math.sin(ang) * 10 * rad - lv * 34 * (1 - rad * 0.6)} rx="11" ry="8" fill={i % 3 ? '#a66836' : '#82502a'}/>);
  }
  return (
    <g>
      <ellipse cx={x} cy={base - 2} rx="150" ry="12" fill="#281c14" opacity=".5"/>
      <path d={`M${x - 165} ${base - 112} H${x + 165} L${x + 118} ${base} H${x - 118} Z`} fill="#ce4848" stroke="#8c2a2a" strokeWidth="5" strokeLinejoin="round"/>
      <path d={`M${x - 150} ${base - 70} H${x + 150} L${x + 140} ${base - 56} H${x - 140} Z`} fill="#eeeee8"/>
      <ellipse cx={x} cy={base - 112} rx="172" ry="20" fill="#e25c5c"/>
      <ellipse cx={x} cy={base - 112} rx="148" ry="13" fill="#462a24"/>
      {kib}
      {lv < 0.02 && <path d={`M${x - 120} ${base - 112} q40 -16 80 -4`} stroke="#ffbebe" strokeWidth="5" fill="none" strokeLinecap="round"/>}
    </g>
  );
};

// Tabletop Christmas tree. level 0 = standing, 1 = fallen over the counter edge; it wobbles while moving.
export const Tree = ({cx, base, level, wobble, t}) => {
  const lv = clamp(level);
  const ang = lv * 78 + Math.sin(t * 22) * 7 * wobble * (1 - lv * 0.6);
  const blink = (i) => 0.55 + 0.45 * Math.sin(t * 5 + i * 1.9);
  const tiers = [[0, 150, 52], [-62, 118, 70], [-118, 86, 88], [-166, 56, 102]];
  const baubles = [[-52, -40, '#e53935'], [48, -78, '#ffd54f'], [-30, -110, '#42a5f5'], [34, -138, '#e53935'], [-6, -170, '#ffd54f'], [-70, -18, '#ffd54f'], [66, -22, '#42a5f5']];
  return (
    <g transform={`translate(${cx} ${base + lv * 40}) rotate(${ang})`}>
      <ellipse cx="0" cy="2" rx="120" ry="10" fill="#281c14" opacity={0.5 * (1 - lv)}/>
      <rect x="-14" y="-30" width="28" height="34" fill="#6d4c2c"/>
      <path d="M-44 4 H44 L36 -26 H-36 Z" fill="#c62828" stroke="#8e1b1b" strokeWidth="4" strokeLinejoin="round"/>
      {tiers.map(([y, w, h], i) => (
        <path key={i} d={`M${-w} ${y - 20} L0 ${y - 20 - h - 40} L${w} ${y - 20} Q0 ${y - 4} ${-w} ${y - 20} Z`} fill={i % 2 ? '#2e7d32' : '#388e3c'} stroke="#1b5e20" strokeWidth="5" strokeLinejoin="round"/>
      ))}
      <path d="M-100 -50 Q-30 -20 0 -80 Q40 -30 98 -70" stroke="#ffd54f" strokeWidth="7" fill="none" strokeLinecap="round" opacity=".9"/>
      {baubles.map(([x, y, c], i) => <circle key={i} cx={x} cy={y} r="11" fill={c} stroke="#fff" strokeWidth="2.5" strokeOpacity=".6" opacity={blink(i)}/>)}
      <path d="M0 -258 l12 26 l28 4 l-20 20 l5 28 l-25 -14 l-25 14 l5 -28 l-20 -20 l28 -4 z" fill="#ffd54f" stroke="#e0a400" strokeWidth="4" strokeLinejoin="round" transform="translate(0 -4)"/>
    </g>
  );
};
