import React, {useMemo} from 'react';
import gsap from 'gsap';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// 3 stacked passes of 1440x810: interface on black, on white (gives its alpha), glass mask.
const W = 1440, H = 810, C = 76, G = 18, B = C * 2 + G; // cell, gap, 2x2 tile
const lerp = (a, b, p) => a + (b - a) * p;
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const blue = '#0a84ff', green = '#30d158';

const useTimeline = () => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const {tl, s} = useMemo(() => {
    const s = {a: 0, k: 0.9, vol: 0.1, tap: 1, open: 0, press: 1, out: 0};
    const tl = gsap.timeline({paused: true});
    tl.fromTo(s, {a: 0}, {a: 1, duration: 0.14, ease: 'none'}, 0)
      .fromTo(s, {k: 0.9}, {k: 1, duration: 0.4, ease: 'expo.out'}, 0)
      .fromTo(s, {vol: 0.1}, {vol: 0.93, duration: 0.6, ease: 'power2.inOut'}, 0.55) // same curve in intro_audio.py
      .to(s, {tap: 0.93, duration: 0.09, ease: 'power2.out'}, 1.12)
      .to(s, {tap: 1, duration: 0.2, ease: 'power2.out'}, 1.21)
      .fromTo(s, {open: 0}, {open: 1, duration: 0.46, ease: 'back.out(1.15)'}, 1.21)
      .fromTo(s, {out: 0}, {out: 1, duration: 0.22, ease: 'power2.in'}, 2.16);
    return {tl, s};
  }, []);
  tl.seek(frame / fps, true);
  return {...s, t: frame / fps};
};

const I = ({size = 34, children, ...p}) => <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" {...p}>{children}</svg>;
const Plane = () => <I><path fill="#fff" stroke="none" d="M22 12c0-.9-1-1.5-2.200-1.500h-4.600L9.800 3H7.700l2.700 7.500H5.800L4 8H2.500l1.100 4-1.100 4H4l1.800-2.500h4.600L7.700 21h2.100l5.400-7.500h4.600c1.200 0 2.200-.6 2.200-1.500z" /></I>;
const Wifi = () => <I><path d="M3 9.500a13 13 0 0 1 18 0M6.300 13a8.200 8.200 0 0 1 11.400 0" /><circle cx="12" cy="17.300" r="1.700" fill="#fff" stroke="none" /></I>;
const Drop = () => <I><circle cx="12" cy="12" r="2" fill="#fff" stroke="none" /><path d="M8.500 16a5.300 5.300 0 1 1 7 0M6 19a9 9 0 1 1 12 0" /></I>;
const Bars = () => <I size={20} stroke="none" fill="#fff"><rect x="2" y="15" width="4" height="6" rx="1" /><rect x="7.500" y="11" width="4" height="10" rx="1" /><rect x="13" y="7" width="4" height="14" rx="1" /><rect x="18.500" y="3" width="4" height="18" rx="1" /></I>;
const Blue = () => <I size={20}><path d="M7 7.500l10 9-5 4.500V3l5 4.500-10 9" /></I>;
const Lock = () => <I size={38} stroke="#ff453a"><path d="M19.500 8.500A8.500 8.500 0 1 0 20.500 12" /><path d="M20.500 4.500v4.300h-4.300" /><rect x="8.700" y="11" width="6.600" height="5" rx="1" fill="#ff453a" /><path d="M10 11V9.700a2 2 0 0 1 4 0V11" strokeWidth="1.500" /></I>;
const Mirror = () => <I size={36}><rect x="3" y="4" width="13" height="10" rx="2" /><rect x="8" y="9" width="13" height="10" rx="2" fill="#777" /></I>;
const Moon = () => <I size={26}><path fill="#fff" stroke="none" d="M20 14.500A8.500 8.500 0 0 1 9.500 4 8.500 8.500 0 1 0 20 14.500z" /></I>;
const Sun = () => <I size={36} stroke="#ffb800"><circle cx="12" cy="12" r="4" fill="#ffb800" /><path d="M12 3v1.500M12 19.500V21M3 12h1.500M19.500 12H21M5.600 5.600l1 1M17.400 17.400l1 1M5.600 18.400l1-1M17.400 6.600l1-1" /></I>;
const Spk = ({c = '#0aa5e0', size = 38}) => <I size={size} stroke={c}><path fill={c} d="M3.500 9.500h3L11 6v12l-4.500-3.500h-3z" /><path d="M14.500 9.500a4 4 0 0 1 0 5M17.500 7a8 8 0 0 1 0 10" /></I>;
const Cast = ({size = 26}) => <I size={size}><path d="M7.500 16.500a6.500 6.500 0 1 1 9 0M5 19a10 10 0 1 1 14 0" /><path d="M12 13l4.500 7h-9z" fill="#fff" stroke="none" /></I>;
const Skip = ({size, back}) => <I size={size} stroke="none" fill="#fff" style={{transform: back ? 'scaleX(-1)' : undefined}}><path d="M2.500 6.200v11.600a.8.8 0 0 0 1.200.7l8.300-5.800v5.100a.8.8 0 0 0 1.200.7l8.500-5.900a.8.8 0 0 0 0-1.300l-8.500-5.800a.8.8 0 0 0-1.200.7v5.100L3.700 5.500a.8.8 0 0 0-1.200.7z" /></I>;
const Pause = ({size}) => <I size={size} stroke="none" fill="#fff"><rect x="5.500" y="4" width="4.600" height="16" rx="1.200" /><rect x="13.900" y="4" width="4.600" height="16" rx="1.200" /></I>;

const Box = ({x, y, w, h, r = 38, mask, fill = 'rgba(70,66,68,.42)', style, children}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: r, overflow: 'hidden', boxSizing: 'border-box',
    background: mask ? '#fff' : fill, boxShadow: mask ? 'none' : 'inset 0 0 0 1.5px rgba(255,255,255,.20)', ...style}}>{mask ? null : children}</div>
);
const Dot = ({x, y, d = 62, c = 'rgba(120,115,118,.45)', children}) => (
  <div style={{position: 'absolute', left: x, top: y, width: d, height: d, borderRadius: d, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{children}</div>
);
const Slider = ({x, v, mask, children}) => (
  <Box x={x} y={B + G} w={C} h={B} r={C / 2} mask={mask}>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: `${v * 100}%`, background: '#fff'}} />
    <div style={{position: 'absolute', left: 19, bottom: 18}}>{children}</div>
  </Box>
);

const Panel = ({s, song, mask}) => {
  const p = s.open, q = Math.min(1, Math.max(0, p)), late = Math.min(1, Math.max(0, (p - 0.45) / 0.45)), gone = Math.max(0, 1 - q * 2.2);
  const PW = 336, PH = 598, tile = {x: B + G, y: 0};
  const x = lerp(tile.x, 6, p), y = lerp(tile.y, -8, p), w = lerp(B, PW, p), h = lerp(B, PH, p);
  const cs = lerp(56, PW - 44, p), cx = lerp(16, 22, p), cy = lerp(16, 22, p);
  const now = song.start + s.t, bar = now / song.duration, ty = lerp(80, PW - 44 + 40, p);
  const side = {opacity: gone, transform: `scale(${1 - 0.08 * q})`, transformOrigin: '50% 40%', position: 'absolute', inset: 0};
  return (
    <div style={{position: 'absolute', left: song.x, top: song.y, width: 2 * B + G, height: 2 * B + G, opacity: s.a * (1 - s.out),
      transform: `scale(${s.k * (1 - 0.1 * s.out)})`, transformOrigin: '50% 50%', fontFamily: 'Inter, -apple-system, sans-serif', color: '#fff'}}>
      {gone > 0 && <div style={side}>
        <Box x={0} y={0} w={B} h={B} mask={mask}>
          <Dot x={16} y={16}><Plane /></Dot><Dot x={92} y={16} c={blue}><Drop /></Dot><Dot x={16} y={92} c={blue}><Wifi /></Dot>
          <Dot x={92} y={92} d={29} c={green}><Bars /></Dot><Dot x={125} y={92} d={29} c={blue}><Blue /></Dot><Dot x={92} y={125} d={29}><I size={18}><path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1" /></I></Dot><Dot x={125} y={125} d={29} c={blue}><I size={19}><circle cx="12" cy="12" r="9" /><path d="M3 12h18M12 3c4 5 4 13 0 18M12 3c-4 5-4 13 0 18" /></I></Dot>
        </Box>
        <Box x={0} y={B + G} w={C} h={C} r={C} fill="#fff" mask={mask}><div style={{position: 'absolute', left: 19, top: 19}}><Lock /></div></Box>
        <Box x={C + G} y={B + G} w={C} h={C} r={C} mask={mask}><div style={{position: 'absolute', left: 20, top: 20}}><Mirror /></div></Box>
        <Box x={0} y={B + 2 * G + C} w={B} h={C} r={C / 2} mask={mask}><Dot x={14} y={15} d={46}><Moon /></Dot>
          <div style={{position: 'absolute', left: 70, top: 20, fontSize: 16, lineHeight: '18px', fontWeight: 500}}>Concen-<br />tration</div></Box>
        <Slider x={B + G} v={0.42} mask={mask}><Sun /></Slider><Slider x={B + 2 * G + C} v={s.vol} mask={mask}><Spk /></Slider>
      </div>}
      <Box x={x} y={y} w={w} h={h} r={lerp(38, 42, q)} mask={mask} style={{transform: `scale(${s.tap})`}}
        fill={`linear-gradient(180deg, ${song.tint}, rgba(58,54,56,.46) 85%)`}>
        <Img src={staticFile(song.cover)} style={{position: 'absolute', left: cx, top: cy, width: cs, height: cs, objectFit: 'cover', borderRadius: 12, boxShadow: `0 8px 26px rgba(0,0,0,${0.35 * q})`}} />
        <div style={{position: 'absolute', right: 16, top: 16, opacity: gone}}><div style={{position: 'relative', width: 44, height: 44}}><Dot x={0} y={0} d={44}><Cast size={24} /></Dot></div></div>
        <div style={{position: 'absolute', left: lerp(16, 22, p), top: ty, width: lerp(B - 28, PW - 100, q), whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
          <div style={{fontSize: lerp(16, Math.min(21, 460 / song.title.length), q), fontWeight: 650, lineHeight: 1.25, overflow: 'hidden', textOverflow: 'ellipsis'}}>{song.title}</div>
          <div style={{fontSize: lerp(15, 19, q), opacity: 0.68, lineHeight: 1.3}}>{song.artist}</div>
        </div>
        <div style={{position: 'absolute', left: 14, right: 14, top: 126, display: 'flex', justifyContent: 'space-between', opacity: gone}}><Skip size={32} back /><Pause size={30} /><Skip size={32} /></div>
        <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, opacity: late}}>
          <div style={{position: 'absolute', right: 24, top: ty + 14, height: 24, display: 'flex', alignItems: 'center', gap: 3}}>
            {[0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{width: 3, borderRadius: 2, background: '#fff', opacity: 0.85, height: 5 + 15 * Math.abs(Math.sin(s.t * (7 + i * 1.7) + i * 1.9))}} />)}</div>
          <div style={{position: 'absolute', left: 22, right: 22, top: ty + 70, height: 8, borderRadius: 4, background: 'rgba(255,255,255,.28)'}}><div style={{width: `${bar * 100}%`, height: 8, borderRadius: 4, background: '#fff'}} /></div>
          <div style={{position: 'absolute', left: 22, right: 22, top: ty + 84, display: 'flex', justifyContent: 'space-between', fontSize: 14, fontWeight: 500, opacity: 0.65, fontVariantNumeric: 'tabular-nums'}}><span>{mmss(now)}</span><span>-{mmss(song.duration - now)}</span></div>
          <div style={{position: 'absolute', left: 62, right: 62, top: ty + 110, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}><Skip size={46} back /><Pause size={48} /><Skip size={46} /></div>
          <div style={{position: 'absolute', left: 20, right: 18, top: ty + 176, display: 'flex', alignItems: 'center', gap: 10}}><Spk c="rgba(255,255,255,.6)" size={18} />
            <div style={{flex: 1, height: 8, borderRadius: 4, background: 'rgba(255,255,255,.28)'}}><div style={{width: `${s.vol * 100}%`, height: 8, borderRadius: 4, background: '#fff'}} /></div><Spk c="rgba(255,255,255,.6)" size={22} /></div>
          <div style={{position: 'absolute', left: PW / 2 - 52, width: 104, height: 34, top: ty + 212, borderRadius: 17, background: 'rgba(255,255,255,.13)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, fontSize: 15, fontWeight: 500}}><Cast size={18} />AirPlay</div>
        </div>
      </Box>
    </div>
  );
};

export const IphonePlayer = (song) => {
  const s = useTimeline();
  return <AbsoluteFill>{['#000', '#fff', 'mask'].map((k, i) => (
    <div key={k} style={{position: 'absolute', top: i * H, width: W, height: H, overflow: 'hidden', background: k === 'mask' ? '#000' : k}}><Panel s={s} song={song} mask={k === 'mask'} /></div>
  ))}</AbsoluteFill>;
};
