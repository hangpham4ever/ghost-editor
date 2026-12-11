#!/usr/bin/env node
// render.mjs — storyboard.json  ->  video 3:4 (1080x1440) MP4 cho Facebook.
//
//   node render.mjs <storyboard.json> [--out video.mp4] [--fps 30] [--preview]
//
// --preview : chỉ xuất ảnh khung giữa mỗi cảnh (preview/scene-XX.jpg) + contact sheet,
//             không dựng video. Dùng để duyệt bố cục trước khi render thật.
//
// Cần: Playwright (require('playwright')) + ffmpeg/ffprobe trong PATH.
// Mọi chuyển động là CSS animation; mỗi khung hình được "tua" đúng thời điểm
// (Web Animations API) rồi chụp, nên kết quả luôn giống nhau giữa các lần render.

import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

// ---------------------------------------------------------------- args
const args = process.argv.slice(2);
if (!args[0] || args[0] === '-h' || args[0] === '--help') {
  console.log(fs.readFileSync(new URL(import.meta.url)).toString().split('\n').slice(1, 12).join('\n'));
  process.exit(args[0] ? 0 : 1);
}
const sbPath = path.resolve(args[0]);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const PREVIEW = args.includes('--preview');
const sb = JSON.parse(fs.readFileSync(sbPath, 'utf8'));
const baseDir = path.dirname(sbPath);
const W = sb.width || 1080, H = sb.height || 1440;
const FPS = Number(opt('--fps', sb.fps || 30));
const OUT = path.resolve(baseDir, opt('--out', sb.out || 'video.mp4'));
const BUILD = path.join(baseDir, 'build');
fs.mkdirSync(BUILD, { recursive: true });

const probeDur = f => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim());
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// **chữ** -> highlight vàng ; __chữ__ -> gạch chân đỏ
const rich = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b class="hl">$1</b>').replace(/__(.+?)__/g, '<u class="ul">$1</u>').replace(/\n/g, '<br>');
const abs = p => p && !/^(https?:|data:)/.test(p) ? 'file://' + path.resolve(baseDir, p) : p;

// ---------------------------------------------------------------- timing
let t = 0;
const scenes = sb.scenes.map((s, i) => {
  let voice = s.voice ? path.resolve(baseDir, s.voice) : null;
  if (!voice && sb.voice_dir) {
    const cand = path.resolve(baseDir, sb.voice_dir, `scene-${String(i + 1).padStart(2, '0')}.mp3`);
    if (fs.existsSync(cand)) voice = cand;
  }
  const vdur = voice ? probeDur(voice) : 0;
  // không có giọng: thời lượng theo độ dài chữ (~16 ký tự/giây đọc phụ đề) cho người xem tắt tiếng
  const readDur = (s.say || '').length / 16 + 1.0;
  const dur = Number(s.dur) || Math.max(3, vdur ? vdur + 0.6 : readDur);
  const sc = { ...s, i, start: t, dur, voice, vdur };
  t += dur;
  return sc;
});
const TOTAL = t;
const theme = { accent: '#d9a441', accent2: '#b3261e', ink: '#f3ead7', bg: '#0b0907', ...(sb.theme || {}) };

// ---------------------------------------------------------------- captions
function captionChunks(say, maxWords = 7) {
  const words = say.replace(/\s+/g, ' ').trim().split(' ').filter(Boolean);
  const chunks = []; let cur = [];
  for (const w of words) {
    cur.push(w);
    const endPunct = /[.,;:!?…]["”»)]?$/.test(w.replace(/\*|_/g, ''));
    if (cur.length >= maxWords || (endPunct && cur.length >= 3)) { chunks.push(cur.join(' ')); cur = []; }
  }
  if (cur.length) chunks.length && cur.length < 3 ? chunks[chunks.length - 1] += ' ' + cur.join(' ') : chunks.push(cur.join(' '));
  return chunks;
}


// ---------------------------------------------------------------- icons (SVG vẽ tay + emoji)
const GOLD = id => `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1b8"/><stop offset=".45" stop-color="#e2b04a"/><stop offset="1" stop-color="#8a5a12"/></linearGradient></defs>`;
const ICONS = {
  // vương miện vua: 5 đỉnh nhọn, đai dày, ngọc đỏ - xanh
  'crown-king': `<svg viewBox="0 0 220 170" xmlns="http://www.w3.org/2000/svg">${GOLD('gk')}
    <path d="M22 132 L12 42 L62 88 L110 18 L158 88 L208 42 L198 132 Z" fill="url(#gk)" stroke="#5a3a08" stroke-width="5" stroke-linejoin="round"/>
    <rect x="16" y="122" width="188" height="34" rx="6" fill="url(#gk)" stroke="#5a3a08" stroke-width="5"/>
    <circle cx="12" cy="40" r="11" fill="#c0262d" stroke="#5a3a08" stroke-width="4"/><circle cx="110" cy="16" r="13" fill="#c0262d" stroke="#5a3a08" stroke-width="4"/><circle cx="208" cy="40" r="11" fill="#c0262d" stroke="#5a3a08" stroke-width="4"/>
    <circle cx="62" cy="139" r="8" fill="#1f7a4d"/><circle cx="110" cy="139" r="10" fill="#c0262d"/><circle cx="158" cy="139" r="8" fill="#1f7a4d"/>
    <path d="M110 60 L122 92 L110 108 L98 92 Z" fill="#c0262d" stroke="#5a3a08" stroke-width="3"/></svg>`,
  // vương miện hoàng hậu: vòm cong mềm, chuỗi ngọc trai, giọt ngọc giữa
  'crown-queen': `<svg viewBox="0 0 220 170" xmlns="http://www.w3.org/2000/svg">${GOLD('gq')}
    <path d="M20 134 Q18 96 48 86 Q70 46 110 30 Q150 46 172 86 Q202 96 200 134 Z" fill="url(#gq)" stroke="#5a3a08" stroke-width="5" stroke-linejoin="round"/>
    <path d="M48 86 Q80 104 110 72 Q140 104 172 86" fill="none" stroke="#5a3a08" stroke-width="4"/>
    <rect x="16" y="124" width="188" height="28" rx="14" fill="url(#gq)" stroke="#5a3a08" stroke-width="5"/>
    ${[[48,86],[66,64],[88,44],[110,30],[132,44],[154,64],[172,86]].map(([x,y])=>`<circle cx="${x}" cy="${y-6}" r="7" fill="#fffaf0" stroke="#b89a5a" stroke-width="2"/>`).join('')}
    <path d="M110 76 Q124 96 110 116 Q96 96 110 76 Z" fill="#2a6fb0" stroke="#5a3a08" stroke-width="3"/>
    ${[40,64,88,132,156,180].map(x=>`<circle cx="${x}" cy="138" r="5" fill="#fffaf0"/>`).join('')}<circle cx="110" cy="138" r="8" fill="#c0262d"/></svg>`,
  dragon: '🐉', tiger: '🐅',
};
const icon = (name, cls) => !name ? '' : ICONS[name]?.startsWith('<svg') ? `<div class="${cls} svg">${ICONS[name]}</div>`
  : `<div class="${cls} emoji">${esc(ICONS[name] || name)}</div>`;
// ---------------------------------------------------------------- scene templates
// Mỗi phần tử animate với delay = start cảnh + offset (giây) — biến CSS --d.
const A = (name, off, dur = 0.7, extra = '') => `style="animation:${name} ${dur}s cubic-bezier(.2,.8,.2,1) calc(var(--s) + ${off}s) both;${extra}"`;
// tách từng từ để hiện lần lượt, vẫn giữ **tô vàng** trải qua nhiều từ
const words = (txt, off, step = 0.09) => {
  let hl = false, n = 0;
  return txt.split(/\s+/).filter(Boolean).map(w => {
    let open = false, close = false;
    if (w.startsWith('**')) { open = true; w = w.slice(2); }
    if (/\*\*[^*]*$/.test(w)) { close = true; w = w.replace(/\*\*/, ''); }
    if (open) hl = true;
    const inner = hl ? `<b class="hl">${esc(w)}</b>` : esc(w);
    if (close) hl = false;
    return `<span class="w" ${A('wordUp', off + step * n++, 0.6)}>${inner}</span>`;
  }).join(' ');
};

const T = {
  hook: s => `
    <div class="kicker" ${A('fadeUp', 0.1)}>${rich(s.kicker || '')}</div>
    <h1 class="title fit" data-max="${s.size || 118}">${words(s.title || '', 0.35)}</h1>
    <div class="rule" ${A('grow', 0.9, 0.9)}></div>
    ${s.sub ? `<p class="sub" ${A('fadeUp', 1.2)}>${rich(s.sub)}</p>` : ''}`,
  year: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <div class="year fit" data-max="${s.size || 260}" ${A('yearIn', 0.15, 1.1)}>${esc(s.year)}</div>
    <div class="rule" ${A('grow', 0.6, 0.9)}></div>
    <h2 class="label" ${A('fadeUp', 0.8)}>${rich(s.label || '')}</h2>
    ${s.text ? `<p class="body" ${A('fadeUp', 1.15)}>${rich(s.text)}</p>` : ''}`,
  quote: s => `
    <div class="qmark" ${A('pop', 0.05, 0.8)}>“</div>
    <blockquote class="quote fit" data-max="${s.size || 76}">${words(s.text || '', 0.3, 0.07)}</blockquote>
    ${s.by ? `<div class="by" ${A('fadeUp', 1.4)}>— ${rich(s.by)}</div>` : ''}`,
  list: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <h2 class="heading" ${A('fadeUp', 0.2)}>${rich(s.heading || '')}</h2>
    <ol class="items fit" data-max="${s.size || 42}">${(s.items || []).map((it, k) => `
      <li ${A('slideIn', 0.6 + k * (s.step || 0.55))}><span class="num">${String(k + 1).padStart(2, '0')}</span><span>${rich(it)}</span></li>`).join('')}
    </ol>`,
  split: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <div class="split">${[s.left, s.right].map((side, k) => `
      <div class="half ${k ? 'r' : 'l'}" ${A(k ? 'fromRight' : 'fromLeft', 0.25 + k * 0.35, 0.9)}>
        ${side.image ? `<div class="tile" style="background-image:url('${abs(side.image)}');${side.image_size ? 'background-size:' + side.image_size + ';' : ''}${side.image_pos ? 'background-position:' + side.image_pos : ''}">${icon(side.icon, 'badge')}</div>` : icon(side.icon, 'glyph')}
        <div class="big">${rich(side.big || '')}</div>
        <div class="small">${rich(side.small || '')}</div>
      </div>`).join('<div class="vs" ' + A('pop', 0.9) + '>' + esc(s.vs || '') + '</div>')}
    </div>
    ${s.note ? `<p class="note" ${A('fadeUp', 1.5)}>${rich(s.note)}</p>` : ''}`,
  stat: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <div class="year fit" data-max="${s.size || 230}" ${A('yearIn', 0.15, 1.1)}>${esc(s.value)}</div>
    <h2 class="label" ${A('fadeUp', 0.7)}>${rich(s.label || '')}</h2>`,
  timeline: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <h2 class="heading" ${A('fadeUp', 0.2)}>${rich(s.heading || '')}</h2>
    <div class="tl fit" data-max="${s.size || 42}"><div class="tl-line" ${A('growY', 0.4, (s.points || []).length * 0.45 + 0.4)}></div>
    ${(s.points || []).map((p, k) => `
      <div class="tl-pt" ${A('slideIn', 0.6 + k * (s.step || 0.45))}><span class="dot"></span>
        <span class="tl-y">${esc(p.year)}</span><span class="tl-t">${rich(p.text)}</span></div>`).join('')}</div>`,
  outro: s => `
    <div class="kicker" ${A('fadeUp', 0.05)}>${rich(s.kicker || '')}</div>
    <h1 class="title fit" data-max="${s.size || 96}">${words(s.title || '', 0.25, 0.07)}</h1>
    <div class="rule" ${A('grow', 0.8, 0.9)}></div>
    ${s.cta ? `<div class="cta" ${A('pop', 1.4, 0.7)}>${rich(s.cta)}</div>` : ''}
    ${s.sub ? `<p class="sub" ${A('fadeUp', 1.8)}>${rich(s.sub)}</p>` : ''}`,
};

function sceneHTML(s) {
  const tpl = T[s.type] || T.hook;
  const kb = `animation:kenburns ${s.dur + 1}s linear calc(var(--s) - 0.3s) both;`;
  const pos = s.image_pos ? `background-position:${s.image_pos};` : '';
  const card = s.image && s.image_mode === 'card';
  // bg: ảnh phủ nền, tối đi để đọc chữ. card: ảnh rõ trong khung, nền là chính ảnh đó làm mờ.
  const img = !s.image ? '' : card
    ? `<div class="img blur" style="background-image:url('${abs(s.image)}');${kb}"></div><div class="imgshade soft"></div>`
    : `<div class="img" style="background-image:url('${abs(s.image)}');${kb}${pos}"></div><div class="imgshade"></div>`;
  const photo = card ? `<div class="photo" style="height:${s.photo_h || 560}px;animation:photoIn .9s cubic-bezier(.2,.8,.2,1) calc(var(--s) + 0.05s) both">
      <div class="photo-in" style="background-image:url('${abs(s.image)}');${kb}${pos}"></div>${s.photo_caption ? `<div class="photo-cap">${rich(s.photo_caption)}</div>` : ''}</div>` : '';
  const caps = s.say && sb.captions !== false ? (() => {
    const ch = captionChunks(s.say, sb.caption_words || 7);
    const total = ch.reduce((a, c) => a + c.length, 0);
    const lead = 0.25, avail = (s.vdur || s.dur - 0.4) - lead;
    let acc = lead;
    return ch.map(c => {
      const d = Math.max(0.9, avail * c.length / total), st = acc; acc += d;
      return `<div class="cap" style="animation:capShow ${d}s linear calc(var(--s) + ${st.toFixed(3)}s) both"><span>${rich(c)}</span></div>`;
    }).join('');
  })() : '';
  return `<section class="scene t-${s.type}" style="--s:${s.start.toFixed(3)}s;animation:sceneVis ${s.dur}s linear ${s.start.toFixed(3)}s both">
    ${img}
    ${s.chapter ? `<div class="chapter" ${A('fadeIn', 0.0, 0.5)}>${rich(s.chapter)}</div>` : ''}
    <div class="content ${s.align || ''} ${card ? 'has-photo' : ''}">${photo}${tpl(s)}</div>
    ${s.source ? `<div class="source" ${A('fadeIn', 0.8)}>Nguồn: ${rich(s.source)}</div>` : ''}
    <div class="caps">${caps}</div>
  </section>`;
}

const css = `
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;0,900;1,700&family=Be+Vietnam+Pro:wght@400;500;700;800&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${W}px;height:${H}px;overflow:hidden;background:${theme.bg};color:${theme.ink};
  font-family:'Be Vietnam Pro','Inter','DejaVu Sans',sans-serif;-webkit-font-smoothing:antialiased}
.stage{position:absolute;inset:0;overflow:hidden;
  background:radial-gradient(120% 80% at 50% 30%, #2a2014 0%, ${theme.bg} 60%, #000 100%)}
.glow{position:absolute;width:1400px;height:1400px;left:-160px;top:-200px;border-radius:50%;
  background:radial-gradient(circle, ${theme.accent}33 0%, transparent 60%);animation:drift ${TOTAL}s linear 0s both}
.scene{position:absolute;inset:0;opacity:0}
.img{position:absolute;inset:-4%;background-size:cover;background-position:center;filter:sepia(.35) contrast(1.08) brightness(.8) saturate(.85)}
.imgshade{position:absolute;inset:0;background:linear-gradient(180deg, ${theme.bg}cc 0%, ${theme.bg}55 35%, ${theme.bg}aa 62%, ${theme.bg}f2 82%)}
.content{position:absolute;left:84px;right:84px;top:150px;bottom:330px;display:flex;flex-direction:column;justify-content:center;gap:26px}
.img.blur{filter:blur(28px) brightness(.45) saturate(1.1);inset:-10%}
.imgshade.soft{background:linear-gradient(180deg, ${theme.bg}66 0%, ${theme.bg}33 40%, ${theme.bg}cc 75%, ${theme.bg}f5 90%)}
.content.has-photo{justify-content:flex-start;top:120px;gap:20px}
.photo{position:relative;flex:none;border-radius:10px;overflow:hidden;border:3px solid ${theme.accent}aa;
  box-shadow:0 30px 80px #000c, 0 0 0 10px #00000055}
.photo-in{position:absolute;inset:-3%;background-size:cover;background-position:center;filter:contrast(1.06) saturate(1.05)}
.photo-cap{position:absolute;left:0;right:0;bottom:0;padding:40px 22px 14px;font:500 24px/1.3 'Be Vietnam Pro';color:#fff;
  background:linear-gradient(transparent, #000c)}
.has-photo .year{font-size:170px}
.tile{position:relative;height:380px;border-radius:8px;background-size:cover;background-position:center;box-shadow:0 10px 40px #000a}
.badge{position:absolute;right:-6px;bottom:-14px;filter:drop-shadow(0 4px 10px #000) drop-shadow(0 0 16px ${theme.accent}99)}
.badge.emoji{font:140px/1 'Noto Color Emoji'}
.badge.svg svg{height:110px}
.content.top{justify-content:flex-start;padding-top:40px}
.chapter{position:absolute;top:58px;left:84px;font:700 24px/1 'Be Vietnam Pro';letter-spacing:.28em;text-transform:uppercase;color:${theme.accent}}
.chapter::before{content:'';display:inline-block;width:38px;height:3px;background:${theme.accent};vertical-align:middle;margin-right:16px}
.kicker{font:700 30px/1.25 'Be Vietnam Pro';letter-spacing:.16em;text-transform:uppercase;color:${theme.accent}}
.title{font:900 118px/1.04 'Playfair Display',serif;letter-spacing:-.01em;text-wrap:balance}
.heading{font:800 66px/1.12 'Playfair Display',serif;text-wrap:balance}
.label{font:800 58px/1.15 'Be Vietnam Pro';text-wrap:balance}
.sub,.body,.note{font:500 38px/1.42 'Be Vietnam Pro';color:${theme.ink}d9;text-wrap:pretty}
.year{font:900 260px/0.9 'Playfair Display',serif;color:transparent;-webkit-text-stroke:3px ${theme.accent};
  background:linear-gradient(180deg, ${theme.accent} 0%, #f6d98b 50%, ${theme.accent} 100%);-webkit-background-clip:text;background-clip:text;white-space:nowrap;padding:.06em 0}
.rule{height:6px;width:220px;background:linear-gradient(90deg, ${theme.accent2}, ${theme.accent});transform-origin:left}
.hl{color:${theme.accent};font-weight:inherit}
.ul{text-decoration:none;box-shadow:inset 0 -0.32em 0 ${theme.accent2}aa}
.w{display:inline-block}
.qmark{font:900 300px/0.6 'Playfair Display',serif;color:${theme.accent};height:150px}
.quote{font:italic 700 76px/1.22 'Playfair Display',serif;text-wrap:balance}
.by{font:700 32px/1.3 'Be Vietnam Pro';color:${theme.accent};letter-spacing:.06em}
.items{list-style:none;display:flex;flex-direction:column;gap:26px;margin-top:10px}
.items{font:600 42px/1.3 'Be Vietnam Pro'}
.items li{display:flex;gap:26px;align-items:flex-start;font:inherit;
  background:linear-gradient(90deg, #ffffff12, transparent);border-left:5px solid ${theme.accent};padding:20px 24px;border-radius:4px}
.num{font:900 1.05em/1.2 'Playfair Display',serif;color:${theme.accent};min-width:64px}
.split{display:flex;align-items:stretch;gap:20px;margin-top:20px}
.half{flex:1;text-align:center;padding:40px 18px;border:2px solid ${theme.accent}66;border-radius:10px;
  background:linear-gradient(180deg, #ffffff10, transparent)}
.half.r{border-color:${theme.accent2}aa}
.glyph{height:200px;display:flex;align-items:center;justify-content:center}
.glyph.svg svg{height:180px;filter:drop-shadow(0 0 24px ${theme.accent}88) drop-shadow(0 8px 10px #000a)}
.glyph.emoji{font:160px/1 'Noto Color Emoji';filter:drop-shadow(0 0 24px ${theme.accent}66)}
.big{font:900 64px/1.1 'Playfair Display',serif;margin-top:18px}
.small{font:500 32px/1.35 'Be Vietnam Pro';margin-top:12px;color:${theme.ink}cc}
.vs{align-self:center;font:900 44px 'Playfair Display';color:${theme.ink}88}
.tl{position:relative;padding-left:60px;display:flex;flex-direction:column;gap:38px;margin-top:10px}
.tl-line{position:absolute;left:18px;top:10px;bottom:10px;width:4px;background:linear-gradient(${theme.accent}, ${theme.accent2});transform-origin:top}
.tl-pt{position:relative;display:flex;flex-direction:column;gap:4px}
.dot{position:absolute;left:-53px;top:12px;width:26px;height:26px;border-radius:50%;background:${theme.bg};border:5px solid ${theme.accent}}
.tl{font-size:42px}
.tl-y{font:900 1.5em/1 'Playfair Display',serif;color:${theme.accent}}
.tl-t{font:500 1em/1.32 'Be Vietnam Pro'}
.cta{align-self:flex-start;font:800 40px/1.2 'Be Vietnam Pro';color:#120d06;background:${theme.accent};padding:20px 34px;border-radius:60px}
.source{position:absolute;right:84px;bottom:300px;font:400 20px/1.3 'Be Vietnam Pro';color:${theme.ink}88;text-align:right;max-width:70%}
.caps{position:absolute;left:60px;right:60px;bottom:110px;height:170px}
.cap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0}
.cap span{font:800 46px/1.28 'Be Vietnam Pro';text-align:center;background:#000000b3;padding:14px 26px;border-radius:12px;
  box-decoration-break:clone;-webkit-box-decoration-break:clone;text-wrap:balance;text-shadow:0 2px 8px #000}
.progress{position:absolute;left:0;top:0;height:8px;background:linear-gradient(90deg, ${theme.accent2}, ${theme.accent});transform-origin:left;
  width:100%;animation:prog ${TOTAL}s linear 0s both}
.brand{position:absolute;right:60px;bottom:52px;font:700 24px/1 'Be Vietnam Pro';letter-spacing:.14em;color:${theme.ink}99;text-transform:uppercase}
.grain{position:absolute;inset:-50%;opacity:.13;mix-blend-mode:overlay;pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
  animation:grain .5s steps(5) 0s infinite}
.vignette{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at center, transparent 55%, #000000b0 100%)}
.flash{position:absolute;inset:0;background:${theme.accent};mix-blend-mode:soft-light;opacity:0;pointer-events:none}
@keyframes sceneVis{0%{opacity:0;transform:scale(1.03)}6%{opacity:1;transform:scale(1)}94%{opacity:1}100%{opacity:0}}
@keyframes fadeUp{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes wordUp{from{opacity:0;transform:translateY(.5em) rotate(2deg);filter:blur(6px)}to{opacity:1;transform:none;filter:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes growY{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes yearIn{from{opacity:0;transform:scale(1.35);letter-spacing:.15em;filter:blur(10px)}to{opacity:1;transform:none;letter-spacing:0;filter:none}}
@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{opacity:1;transform:scale(1.06)}100%{transform:scale(1)}}
@keyframes slideIn{from{opacity:0;transform:translateX(-60px)}to{opacity:1;transform:none}}
@keyframes fromLeft{from{opacity:0;transform:translateX(-120px)}to{opacity:1;transform:none}}
@keyframes fromRight{from{opacity:0;transform:translateX(120px)}to{opacity:1;transform:none}}
@keyframes capShow{0%{opacity:0;transform:translateY(12px)}8%{opacity:1;transform:none}92%{opacity:1}100%{opacity:0}}
@keyframes kenburns{from{transform:scale(1.02) translate(0,0)}to{transform:scale(1.14) translate(-1.5%,-1%)}}
@keyframes prog{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes drift{from{transform:translate(0,0)}to{transform:translate(120px,260px)}}
@keyframes grain{0%{transform:translate(0,0)}20%{transform:translate(-5%,3%)}40%{transform:translate(4%,-6%)}60%{transform:translate(-3%,5%)}80%{transform:translate(6%,2%)}100%{transform:translate(0,0)}}
@keyframes photoIn{from{opacity:0;transform:translateY(-30px) scale(.96) rotate(-1deg)}to{opacity:1;transform:none}}
@keyframes flash{0%{opacity:0}30%{opacity:.55}100%{opacity:0}}
`;

const html = `<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>${css}</style></head><body>
<div class="stage"><div class="glow"></div>
${scenes.map(sceneHTML).join('\n')}
${scenes.slice(1).map(s => `<div class="flash" style="animation:flash .6s ease-out ${s.start.toFixed(3)}s both"></div>`).join('')}
<div class="grain"></div><div class="vignette"></div><div class="progress"></div>
${sb.brand ? `<div class="brand">${esc(sb.brand)}</div>` : ''}
</div>
<script>
// co chữ cho vừa khung (.fit / data-max)
window.fitAll = () => document.querySelectorAll('.fit').forEach(el => {
  let fs = Number(el.dataset.max) || 100; el.style.fontSize = fs + 'px';
  const box = el.closest('.content');
  const over = () => el.scrollWidth > el.clientWidth + 2 || box.scrollHeight > box.clientHeight + 2;
  while (over() && fs > 28) { fs -= 4; el.style.fontSize = fs + 'px'; }
});
window.seek = ms => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } };
</script></body></html>`;
const htmlPath = path.join(BUILD, 'index.html');
fs.writeFileSync(htmlPath, html);

// ---------------------------------------------------------------- render frames
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
await page.goto('file://' + htmlPath, { waitUntil: 'networkidle' });
await page.evaluate(async () => { await document.fonts.ready; });
// mọi .scene đều có opacity:0 lúc đo -> đo với scene đang hiện
await page.evaluate(() => { document.querySelectorAll('.scene').forEach(s => s.style.opacity = 1); fitAll(); document.querySelectorAll('.scene').forEach(s => s.style.opacity = ''); });

if (PREVIEW) {
  const dir = path.join(baseDir, 'preview'); fs.mkdirSync(dir, { recursive: true });
  const shots = [];
  for (const s of scenes) {
    const at = s.start + Math.min(s.dur - 0.5, Math.max(2.4, s.dur * 0.7));
    await page.evaluate(ms => seek(ms), at * 1000);
    const f = path.join(dir, `scene-${String(s.i + 1).padStart(2, '0')}.jpg`);
    await page.screenshot({ path: f, type: 'jpeg', quality: 85 }); shots.push(f);
  }
  await browser.close();
  const cols = Math.min(4, shots.length);
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...shots.flatMap(f => ['-i', f]), '-filter_complex',
    shots.map((_, k) => `[${k}]scale=360:480[s${k}]`).join(';') + ';' + shots.map((_, k) => `[s${k}]`).join('') +
    `xstack=inputs=${shots.length}:layout=${shots.map((_, k) => `${(k % cols) * 360}_${Math.floor(k / cols) * 480}`).join('|')}:fill=black`,
    path.join(dir, 'sheet.jpg')].filter(Boolean));
  console.log(`preview: ${shots.length} cảnh, tổng ${TOTAL.toFixed(1)}s -> ${path.join(dir, 'sheet.jpg')}`);
  process.exit(0);
}

const silent = path.join(BUILD, 'video_silent.mp4');
const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
const N = Math.ceil(TOTAL * FPS);
const t0 = Date.now();
for (let f = 0; f < N; f++) {
  await page.evaluate(ms => seek(ms), (f / FPS) * 1000);
  const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (f % (FPS * 5) === 0) process.stdout.write(`\rkhung ${f}/${N} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
}
// ảnh bìa: cảnh 1 khi tiêu đề đã hiện đủ
await page.evaluate(ms => seek(ms), Math.min(scenes[0].dur - 0.3, 3.0) * 1000);
await page.screenshot({ path: path.join(baseDir, 'cover.jpg'), type: 'jpeg', quality: 92 });
ff.stdin.end();
await new Promise((res, rej) => ff.on('close', c => c ? rej(new Error('ffmpeg ' + c)) : res()));
await browser.close();
console.log(`\nđã dựng hình: ${silent}`);

// ---------------------------------------------------------------- audio: giọng + nhạc nền tổng hợp + tiếng "boom" chuyển cảnh
const audio = path.join(BUILD, 'mix.m4a');
const inputs = [], filters = [], mixes = [];
const hasVoice = scenes.some(s => s.voice);
const music = sb.music ? path.resolve(baseDir, sb.music) : null;
let k = 0;
if (music && fs.existsSync(music)) {
  inputs.push('-stream_loop', '-1', '-i', music);
} else if (sb.music !== false) {
  // nền "drone" trầm, sử thi — tự tổng hợp, không vướng bản quyền
  inputs.push('-f', 'lavfi', '-t', String(TOTAL), '-i',
    `aevalsrc=0.10*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.09*t))+0.06*sin(2*PI*82.41*t)*(0.5+0.5*sin(2*PI*0.05*t+1))+0.05*sin(2*PI*110*t)+0.035*sin(2*PI*130.81*t)*(0.5+0.5*sin(2*PI*0.13*t))+0.02*sin(2*PI*164.81*t):s=44100:c=stereo`);
}
if (inputs.length) {
  filters.push(`[${k}:a]atrim=0:${TOTAL},lowpass=f=900,volume=${hasVoice ? 0.45 : 0.9},afade=t=in:d=2,afade=t=out:st=${Math.max(0, TOTAL - 2.5)}:d=2.5[m]`);
  mixes.push('[m]'); k++;
}
for (const s of scenes.slice(1)) {
  if (sb.hits === false) break;
  inputs.push('-f', 'lavfi', '-t', '1.4', '-i', `aevalsrc=0.9*sin(2*PI*(48-20*t)*t)*exp(-3.2*t)+0.15*(random(0)-0.5)*exp(-9*t):s=44100:c=stereo`);
  const ms = Math.round(s.start * 1000);
  filters.push(`[${k}:a]lowpass=f=400,volume=0.55,adelay=${ms}|${ms}[h${k}]`); mixes.push(`[h${k}]`); k++;
}
for (const s of scenes.filter(s => s.voice)) {
  inputs.push('-i', s.voice);
  const ms = Math.round((s.start + 0.25) * 1000);
  filters.push(`[${k}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay=${ms}|${ms},volume=1.6[v${k}]`); mixes.push(`[v${k}]`); k++;
}
if (mixes.length) {
  filters.push(`${mixes.join('')}amix=inputs=${mixes.length}:normalize=0:duration=longest,atrim=0:${TOTAL},alimiter=limit=0.9,loudnorm=I=-15:TP=-1.5:LRA=11[out]`);
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...inputs, '-filter_complex', filters.join(';'), '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', audio]);
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', silent, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', OUT]);
} else fs.copyFileSync(silent, OUT);
fs.writeFileSync(path.join(BUILD, 'timing.json'), JSON.stringify(scenes.map(s => ({ i: s.i + 1, type: s.type, start: +s.start.toFixed(2), dur: +s.dur.toFixed(2), voice: !!s.voice })), null, 1));
console.log(`XONG: ${OUT}  (${TOTAL.toFixed(1)}s, ${W}x${H}, ${FPS}fps)  + cover.jpg`);
