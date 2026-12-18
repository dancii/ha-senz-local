/**
 * Dashboard card of the SENZ WIFI Local integration, which serves it itself.
 * Icons: Material Design Icons (pictogrammers.com), Apache License 2.0, unchanged;
 * see THIRD_PARTY_NOTICES in this folder.
 */
const ICONS = {
  'heating-coil': 'M19 17C20.21 17 22 16.2 22 14S20.21 11 19 11H17V9H19C21.2 9 22 7.21 22 6C22 3.8 20.21 3 19 3H17V2H16V3H8V2H7V3H2V5H7V7H5C3.79 7 2 7.8 2 10S3.79 13 5 13H7V15H5C3.79 15 2 15.8 2 18S3.79 21 5 21H7V22H8V21H16V22H17V21H22V19H17V17H19M19 13C19.45 13 20 13.19 20 14S19.45 15 19 15H17V13H19M16 11H8V9H16V11M19 5C19.45 5 20 5.2 20 6C20 6.45 19.81 7 19 7H17V5H19M8 5H16V7H8V5M5 11C4.55 11 4 10.81 4 10S4.55 9 5 9H7V11H5M8 13H16V15H8V13M5 19C4.55 19 4 18.81 4 18S4.55 17 5 17H7V19H5M16 19H8V17H16V19Z',
  'fire': 'M17.66 11.2C17.43 10.9 17.15 10.64 16.89 10.38C16.22 9.78 15.46 9.35 14.82 8.72C13.33 7.26 13 4.85 13.95 3C13 3.23 12.17 3.75 11.46 4.32C8.87 6.4 7.85 10.07 9.07 13.22C9.11 13.32 9.15 13.42 9.15 13.55C9.15 13.77 9 13.97 8.8 14.05C8.57 14.15 8.33 14.09 8.14 13.93C8.08 13.88 8.04 13.83 8 13.76C6.87 12.33 6.69 10.28 7.45 8.64C5.78 10 4.87 12.3 5 14.47C5.06 14.97 5.12 15.47 5.29 15.97C5.43 16.57 5.7 17.17 6 17.7C7.08 19.43 8.95 20.67 10.96 20.92C13.1 21.19 15.39 20.8 17.03 19.32C18.86 17.66 19.5 15 18.56 12.72L18.43 12.46C18.22 12 17.66 11.2 17.66 11.2M14.5 17.5C14.22 17.74 13.76 18 13.4 18.1C12.28 18.5 11.16 17.94 10.5 17.28C11.69 17 12.4 16.12 12.61 15.23C12.78 14.43 12.46 13.77 12.33 13C12.21 12.26 12.23 11.63 12.5 10.94C12.69 11.32 12.89 11.7 13.13 12C13.9 13 15.11 13.44 15.37 14.8C15.41 14.94 15.43 15.08 15.43 15.23C15.46 16.05 15.1 16.95 14.5 17.5H14.5Z',
  'palm-tree': 'M12 9C13.59 16.61 10 22 10 22H13C14.88 16.2 14 12.09 13.5 10M15.66 7.16C15.83 7.37 16 7.59 16.13 7.82C17.84 10.53 17.5 13.95 15.5 16.26C16.34 14.21 16.22 11.79 14.95 9.77C14.87 9.64 14.78 9.53 14.7 9.41C14.11 8.58 13.36 7.92 12.54 7.43C9.66 8.35 7.58 11.04 7.58 14.22C7.58 14.96 7.69 15.67 7.89 16.33C7.05 15.16 6.56 13.73 6.56 12.19C6.56 9.84 7.7 7.76 9.45 6.46C8 6.35 6.46 6.67 5.12 7.5C4.5 7.91 3.96 8.38 3.5 8.91C4.05 7.58 5 6.39 6.3 5.57C7.8 4.63 9.5 4.32 11.14 4.56C10.73 4 10.23 3.47 9.63 3C9.05 2.58 8.42 2.24 7.76 2C9.2 2.04 10.64 2.5 11.87 3.43C12.5 3.9 13 4.47 13.4 5.07C13.5 5.07 13.59 5.06 13.69 5.06C16.89 5.06 19.6 7.17 20.5 10.08C19.38 8.5 17.65 7.43 15.66 7.16Z',
  'power': 'M16.56,5.44L15.11,6.89C16.84,7.94 18,9.83 18,12A6,6 0 0,1 12,18A6,6 0 0,1 6,12C6,9.83 7.16,7.94 8.88,6.88L7.44,5.44C5.36,6.88 4,9.28 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12C20,9.28 18.64,6.88 16.56,5.44M13,3H11V13H13',
  'minus': 'M19,13H5V11H19V13Z',
  'plus': 'M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z',
  'close': 'M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z',
  'delete-outline': 'M6,19A2,2 0 0,0 8,21H16A2,2 0 0,0 18,19V7H6V19M8,9H16V19H8V9M15.5,4L14.5,3H9.5L8.5,4H5V6H19V4H15.5Z',
  'chevron-left': 'M15.41,16.58L10.83,12L15.41,7.41L14,6L8,12L14,18L15.41,16.58Z',
  'tune-variant': 'M8 13C6.14 13 4.59 14.28 4.14 16H2V18H4.14C4.59 19.72 6.14 21 8 21S11.41 19.72 11.86 18H22V16H11.86C11.41 14.28 9.86 13 8 13M8 19C6.9 19 6 18.1 6 17C6 15.9 6.9 15 8 15S10 15.9 10 17C10 18.1 9.1 19 8 19M19.86 6C19.41 4.28 17.86 3 16 3S12.59 4.28 12.14 6H2V8H12.14C12.59 9.72 14.14 11 16 11S19.41 9.72 19.86 8H22V6H19.86M16 9C14.9 9 14 8.1 14 7C14 5.9 14.9 5 16 5S18 5.9 18 7C18 8.1 17.1 9 16 9Z',
  'calendar-edit': 'M19,3H18V1H16V3H8V1H6V3H5A2,2 0 0,0 3,5V19A2,2 0 0,0 5,21H10V19H5V8H19V9H21V5A2,2 0 0,0 19,3M21.7,13.35L20.7,14.35L18.65,12.35L19.65,11.35C19.85,11.14 20.19,11.13 20.42,11.35L21.7,12.63C21.89,12.83 21.89,13.15 21.7,13.35M12,18.94L18.07,12.88L20.12,14.88L14.06,21H12V18.94Z',
  'content-cut': 'M19,3L13,9L15,11L22,4V3M12,12.5A0.5,0.5 0 0,1 11.5,12A0.5,0.5 0 0,1 12,11.5A0.5,0.5 0 0,1 12.5,12A0.5,0.5 0 0,1 12,12.5M6,20A2,2 0 0,1 4,18C4,16.89 4.9,16 6,16A2,2 0 0,1 8,18C8,19.11 7.1,20 6,20M6,8A2,2 0 0,1 4,6C4,4.89 4.9,4 6,4A2,2 0 0,1 8,6C8,7.11 7.1,8 6,8M9.64,7.64C9.87,7.14 10,6.59 10,6A4,4 0 0,0 6,2A4,4 0 0,0 2,6A4,4 0 0,0 6,10C6.59,10 7.14,9.87 7.64,9.64L10,12L7.64,14.36C7.14,14.13 6.59,14 6,14A4,4 0 0,0 2,18A4,4 0 0,0 6,22A4,4 0 0,0 10,18C10,17.41 9.87,16.86 9.64,16.36L12,14L19,21H22V20L9.64,7.64Z',
  'restart': 'M12,4C14.1,4 16.1,4.8 17.6,6.3C20.7,9.4 20.7,14.5 17.6,17.6C15.8,19.5 13.3,20.2 10.9,19.9L11.4,17.9C13.1,18.1 14.9,17.5 16.2,16.2C18.5,13.9 18.5,10.1 16.2,7.7C15.1,6.6 13.5,6 12,6V10.6L7,5.6L12,0.6V4M6.3,17.6C3.7,15 3.3,11 5.1,7.9L6.6,9.4C5.5,11.6 5.9,14.4 7.8,16.2C8.3,16.7 8.9,17.1 9.6,17.4L9,19.4C8,19 7.1,18.4 6.3,17.6Z',
};
const I = (n, s = '') => `<svg class="i ${s}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[n]}"/></svg>`;
const KEYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];
const D = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const DAY = 1440, SLOTS = 7, WIDE = '(min-width: 700px)';

const clone = x => JSON.parse(JSON.stringify(x));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const tt = m => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
const mins = s => { const [h, m] = s.split(':'); return h * 60 + +m; };
const deg = v => (v === null || v === undefined || Number.isNaN(+v) ? '–' : `${Math.round(v * 10) / 10}°`);

/* Days are 'YYYY-MM-DD' everywhere; noon keeps them clear of clock changes. */
const dat = s => { const [y, m, d] = s.split('-'); return new Date(y, m - 1, d, 12); };
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const plus = (s, n) => { const d = dat(s); d.setDate(d.getDate() + n); return iso(d); };
const short = s => `${dat(s).getDate()} ${MON[dat(s).getMonth()]}`;
const span = (a, b) => (a === b ? short(a) : a.slice(0, 7) === b.slice(0, 7) ? `${dat(a).getDate()}–${short(b)}` : `${short(a)} – ${short(b)}`);

/* Events are {t: minutes, v: °C}; a program is a list of 7 days of events. */
const merge = e => e.filter((x, i) => !i || x.v !== e[i - 1].v);
const segs = e => e.map((x, i) => ({ from: x.t, to: e[i + 1]?.t ?? DAY, v: x.v })).filter(x => x.to > x.from);
const valueAt = (e, m) => e.reduce((v, x) => (x.t <= m ? x.v : v), e[0].v);
const heat = t => `color-mix(in srgb, var(--hot) ${clamp((t - 18) / 6 * 100, 0, 100)}%, var(--cool))`;

function dayNames(days) {
  const s = [...days].sort((a, b) => a - b), out = [];
  if (s.length === 7) return 'Every day';
  for (let i = 0; i < s.length;) {
    let j = i;
    while (s[j + 1] === s[j] + 1) j++;
    out.push(j - i > 1 ? `${D[s[i]]}–${D[s[j]]}` : s.slice(i, j + 1).map(d => D[d]).join(', '));
    i = j + 1;
  }
  return out.join(', ');
}
function groups(program) {
  const g = [];
  program.forEach((e, d) => { const f = g.find(x => same(x.e, e)); if (f) f.days.push(d); else g.push({ e, days: [d] }); });
  return g;
}
/* A day whose first event is later than 00:00 starts with the end of the day before. */
function readProgram(program) {
  const days = KEYS.map(k => (program[k] || []).map(e => ({ t: mins(e.time), v: e.temperature })));
  return days.map((e, d) => {
    if (e.length && e[0].t === 0) return e;
    let v = e[0]?.v ?? 20;
    for (let b = 1; b <= 7; b++) { const p = days[(d + 7 - b) % 7]; if (p.length) { v = p[p.length - 1].v; break; } }
    return [{ t: 0, v }, ...e];
  });
}

/* ---- HTML pieces ---- */
const B = (a, h, c = '', x = '') => `<button data-a="${a}" class="${c}" ${x}>${h}</button>`;
const step = (a, v, label) => `<div class="step" role="group" aria-label="${label}">${B(`${a}:-1`, I('minus'), 'ib', 'aria-label="Lower"')}<b>${v}</b>${B(`${a}:1`, I('plus'), 'ib', 'aria-label="Higher"')}</div>`;
const bar = (e, now, cls = '') => `<div class="bar ${cls}">${segs(e).map(s => `<span style="width:${(s.to - s.from) / 14.4}%;background:${heat(s.v)}">${s.to - s.from >= (s.v % 1 ? 180 : 120) ? deg(s.v) : ''}</span>`).join('')}${now === null ? '' : `<i class="now" style="left:${now / 14.4}%"></i>`}</div>`;
const axis = '<div class="ax"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>';

/* Patches the page in place, so an open time picker or a drag survives. */
function morph(o, n, active) {
  if (o.nodeType !== n.nodeType || o.nodeName !== n.nodeName) { o.replaceWith(n); return; }
  if (o.nodeType !== 1) { if (o.data !== n.data) o.data = n.data; return; }
  for (const x of [...o.attributes]) if (!n.hasAttribute(x.name)) o.removeAttribute(x.name);
  for (const x of n.attributes) if (o.getAttribute(x.name) !== x.value) o.setAttribute(x.name, x.value);
  if (o.nodeName === 'INPUT') {
    const v = n.getAttribute('value');
    if (o !== active && o.value !== v) o.value = v;
    return;
  }
  const a = [...o.childNodes], b = [...n.childNodes];
  b.forEach((x, i) => (a[i] ? morph(a[i], x, active) : o.append(x)));
  a.slice(b.length).forEach(x => x.remove());
}

const CSS = `
:host{display:block;
--pri:var(--primary-color,#03a9f4);--on-pri:var(--text-primary-color,#fff);--ink:var(--primary-text-color,#212121);--dim:var(--secondary-text-color,#616161);--face:var(--ha-card-background,var(--card-background-color,#fff));
--line:var(--divider-color,#e0e0e0);--soft:color-mix(in srgb,var(--ink) 7%,transparent);--soft2:color-mix(in srgb,var(--ink) 22%,transparent);--pri-bg:color-mix(in srgb,var(--pri) 20%,transparent);
--fire:#b34f00;--fire-bg:#ffe9d3;--sea:#00695f;--sea-bg:#d7f0ec;--bad:var(--error-color,#b3261e);--cool:#dde4ea;--hot:#ffa63d;--seg:#212121}
:host([dark]){color-scheme:dark;--fire:#ffa040;--fire-bg:#4a2d10;--sea:#4db6ac;--sea-bg:#123a36;--cool:#37424a;--hot:#b85c00;--seg:#fff}
*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
ha-card{display:block;color:var(--ink);font-size:16px;line-height:1.4;container-type:inline-size}
button,input{font:inherit;color:inherit}button{border:0;background:none;padding:0;cursor:pointer}
:focus-visible{outline:2px solid var(--pri);outline-offset:2px}
svg.i{width:24px;height:24px;fill:currentColor;flex:none;display:block}svg.s{width:20px;height:20px}
.card{padding:12px}.card.large{padding:16px}
.row{display:flex;align-items:center;gap:8px}.grow{flex:1}.col{display:flex;flex-direction:column;gap:12px}
.b1{font-size:15px;font-weight:500}.b2{font-size:14px;color:var(--dim)}
.ib{width:44px;height:44px;border-radius:12px;background:var(--soft);display:grid;place-items:center;flex:none}
button:disabled{opacity:.45;cursor:default}
.btn{min-height:44px;padding:4px 16px;border-radius:12px;background:var(--soft);font-weight:500;font-size:15px;display:inline-flex;align-items:center;justify-content:center;gap:8px}
.btn.p{background:var(--pri);color:var(--on-pri)}.btn.f{background:var(--fire-bg);color:var(--fire)}.btn.s{background:var(--sea-bg);color:var(--sea)}
.step{display:flex;align-items:center;background:var(--soft);border-radius:12px}.step b{flex:1;text-align:center;font-weight:500;min-width:54px;white-space:nowrap}.step .ib{background:none}
.in{min-height:44px;border:0;border-radius:12px;background:var(--soft);padding:0 8px;width:100%;font-size:16px;text-align:center}
.lab{font-size:14px;color:var(--dim);margin-bottom:5px;display:block}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{min-height:40px;padding:0 13px;border-radius:20px;background:var(--soft);font-size:14px;font-weight:500}
.chip.on{background:var(--pri-bg);box-shadow:inset 0 0 0 2px var(--pri)}
.days{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}.days button{height:44px;border-radius:12px;background:var(--soft);font-size:14px;font-weight:500}.days .on{background:var(--pri);color:var(--on-pri)}
.bar{position:relative;display:flex;height:30px;border-radius:8px;overflow:hidden;color:var(--seg)}.bar.thin{height:22px}
.bar span{display:grid;place-items:center;font-size:13px;font-weight:500;overflow:hidden;white-space:nowrap}
.now{position:absolute;top:0;bottom:0;width:3px;margin-left:-1px;background:var(--ink);box-shadow:0 0 0 1px var(--face);pointer-events:none}
.ax{display:flex;justify-content:space-between;font-size:13px;color:var(--dim);margin-top:3px}
.err{color:var(--bad);font-size:14px}.ok{color:var(--sea);font-size:14px}
.sw{width:48px;height:28px;border-radius:14px;background:var(--soft2);position:relative;flex:none}.sw::after{content:"";position:absolute;left:4px;top:4px;width:20px;height:20px;border-radius:50%;background:#fff;transition:.15s}.sw.on{background:var(--pri)}.sw.on::after{left:24px}
hr{border:0;border-top:1px solid var(--line);margin:0;width:100%}
.ic{width:42px;height:42px;border-radius:50%;display:grid;place-items:center;background:var(--soft);color:var(--dim);flex:none}
.ic.fire{background:var(--fire-bg);color:var(--fire)}.ic.sea{background:var(--sea-bg);color:var(--sea)}.ic.pri{background:var(--pri-bg);color:var(--pri)}
.mchips{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:8px}
.mchip{display:flex;background:var(--soft);border-radius:12px;overflow:hidden;min-height:46px}.mchip button{display:flex;align-items:center;justify-content:center;gap:6px;font-size:14px;font-weight:500;flex:1;padding:0 6px}
.mchip .more{flex:0 0 38px;border-left:2px solid var(--face)}.mchip.fire{background:var(--fire-bg);color:var(--fire)}.mchip.sea{background:var(--sea-bg);color:var(--sea)}.mchip.open{box-shadow:inset 0 0 0 2px var(--pri)}
.per{display:grid;grid-template-columns:1fr auto 1fr 44px;gap:6px;align-items:center}.per .step{grid-column:1/4}.per+.per{border-top:1px solid var(--line);padding-top:12px}
.huge{font-size:60px;font-weight:300;line-height:1;letter-spacing:-.02em}
.gr{position:relative;height:150px;margin:8px 0 0}.gr svg{width:100%;height:100%;display:block;overflow:visible}.gr i{position:absolute;right:0;font-style:normal;font-size:13px;color:var(--dim);transform:translateY(-50%)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.tile{min-height:72px;border-radius:14px;background:var(--soft);display:grid;place-items:center;align-content:center;gap:3px;font-size:14px;font-weight:500;padding:6px}
.tile.fire{background:var(--fire-bg);color:var(--fire)}.tile.sea{background:var(--sea-bg);color:var(--sea)}.tile.two{grid-column:span 2}.tile.full{grid-column:1/-1}
.tl{position:relative;height:96px;margin:30px 0 0;user-select:none;-webkit-user-select:none;color:var(--seg)}
.tl .sg{position:absolute;top:0;bottom:0;display:grid;place-items:center;font-weight:500;font-size:14px;overflow:hidden}.tl .sg.on{box-shadow:inset 0 0 0 3px var(--pri)}
.tl .h{position:absolute;top:-6px;bottom:-6px;width:36px;margin-left:-18px;touch-action:none;cursor:ew-resize;z-index:2;color:var(--ink)}.tl .h::before{content:"";position:absolute;left:15px;width:6px;top:0;bottom:0;border-radius:3px;background:var(--ink);box-shadow:0 0 0 1px var(--face)}
.tl .h em{position:absolute;bottom:100%;left:50%;font-style:normal;font-size:13px;font-weight:500;padding-bottom:2px}
@container (min-width:640px){.main{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:24px;align-items:end}.gr{height:200px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}`;

/* Made late: see the end of this file. */
const makeCard = () => class SenzLocalCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card></ha-card>`;
    this._config = {};
    this._programs = null; // {1: [7 days], 2: …, 3: …} as the thermostat has them
    this._drafts = {};
    this._history = [];
    this._media = matchMedia(WIDE);
    this._redraw = () => this._draw();
    const root = this.shadowRoot;
    root.addEventListener('click', e => this._click(e));
    root.addEventListener('input', e => this._input(e));
    root.addEventListener('pointerdown', e => this._drag(e));
    root.addEventListener('keydown', e => this._key(e));
  }

  /* ---- what Home Assistant asks of a card ---- */
  static getStubConfig(hass) { return { entity: this._find(hass) || '' }; }
  static _find(hass) {
    return Object.values(hass?.entities || {}).find(e => e.platform === 'senz_local' && e.entity_id.startsWith('climate.'))?.entity_id;
  }
  static getConfigForm() {
    return {
      schema: [
        { name: 'entity', required: true, selector: { entity: { filter: { integration: 'senz_local', domain: 'climate' } } } },
        { name: 'name', selector: { text: {} } },
        { name: 'layout', selector: { select: { mode: 'dropdown', options: [
          { value: 'auto', label: 'Automatic: by screen width' },
          { value: 'compact', label: 'Compact, for a phone' },
          { value: 'large', label: 'Large, with a graph' }] } } },
      ],
      computeLabel: s => ({ entity: 'Thermostat', name: 'Name', layout: 'Layout' })[s.name],
      computeHelper: s => (s.name === 'name' ? 'Leave empty for the name of the thermostat.' : undefined),
    };
  }
  setConfig(config) {
    if (config.layout && !['auto', 'compact', 'large'].includes(config.layout)) throw new Error('layout has to be auto, compact or large');
    if (config.entity && !config.entity.startsWith('climate.')) throw new Error('entity has to be the climate entity of the thermostat');
    if (config.entity !== this._config.entity) { this._programs = null; this._drafts = {}; this._edit = null; this._open = null; this._id = undefined; this._history = []; this._historyAt = 0; }
    this._config = config;
    this._draw();
  }
  getCardSize() { return this._large ? 10 : 5; }
  getGridOptions() { return { columns: 12, min_columns: 9 }; }
  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    const id = this._entity, mine = h => [h.states[id], h.states[this._other('select')], h.states[this._other('sensor')], h.themes?.darkMode];
    if (old && this._seen && mine(hass).every((x, i) => x === this._seen[i])) return;
    this._seen = mine(hass);
    this._load();
    this._draw();
  }
  connectedCallback() {
    this._timer = setInterval(this._redraw, 15000);
    this._media.addEventListener('change', this._redraw);
    this._draw();
  }
  disconnectedCallback() {
    clearInterval(this._timer);
    this._media.removeEventListener('change', this._redraw);
  }

  /* ---- what the thermostat says ---- */
  get _entity() { return this._config.entity || this.constructor._find(this._hass); }
  get _state() { return this._hass?.states[this._entity]; }
  get _a() { return this._state?.attributes || {}; }
  get _large() { return this._config.layout === 'large' || (this._config.layout !== 'compact' && this._media.matches); }
  _other(domain) {
    const all = this._hass?.entities || {}, device = all[this._entity]?.device_id;
    return device && Object.values(all).find(e => e.device_id === device && e.platform === 'senz_local' && e.entity_id.startsWith(`${domain}.`))?.entity_id;
  }
  /* A moment on the clock of Home Assistant, which can differ from the browser's. */
  _clock(ms = Date.now()) {
    const p = {};
    for (const x of new Intl.DateTimeFormat('en-GB', { timeZone: this._hass.config?.time_zone, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }).formatToParts(ms)) p[x.type] = x.value;
    const day = `${p.year}-${p.month}-${p.day}`;
    return { day, m: p.hour * 60 + +p.minute, wd: (dat(day).getDay() + 6) % 7 };
  }
  _next() {
    const p = this._programs?.[this._a.program];
    if (!p) return null;
    const { m, wd } = this._clock(), v = valueAt(p[wd], m);
    for (let i = 0; i < 8; i++) for (const x of p[(wd + i) % 7]) if ((i || x.t > m) && x.v !== v) return { ...x, text: `${i > 1 ? `${D[(wd + i) % 7]} ` : ''}${tt(x.t)}` };
    return null;
  }
  _status() {
    const st = this._state, a = this._a, end = a.temporary_until?.slice(11, 16);
    if (st.state === 'off') return { k: 'off', s: 'Off', c: '' };
    if (a.preset_mode === 'boost') return { k: 'boost', s: `Boost until ${end}`, c: 'fire', end };
    if (a.preset_mode === 'holiday') return { k: 'holiday', s: `Holiday until ${a.holiday_return_time && a.holiday_last_day === this._clock().day ? a.holiday_return_time : short(a.holiday_last_day)}`, c: 'sea' };
    const c = this._heating ? 'fire' : 'pri';
    if (a.temporary_change) return { k: 'temporary', s: `Changed until ${end}`, c };
    if (st.state === 'heat') return { k: 'manual', s: 'Manual, until you change it', c };
    const n = this._next();
    if (a.hvac_action === 'preheating' && n) return { k: 'program', s: `Warming up for ${n.text}`, c };
    return { k: 'program', s: `Program ${a.program ?? '–'}${n ? ` until ${n.text}` : ''}`, c };
  }
  get _heating() { return ['heating', 'preheating'].includes(this._a.hvac_action); }
  get _target() { return this._wish ?? this._a.temperature; }
  _limit(v, d) { return clamp(Math.round((v + d * 0.5) * 2) / 2, this._a.min_temp ?? 5, this._a.max_temp ?? 35); }

  async _load(force) {
    const st = this._state, id = this._a.schedule_id;
    if (!st || st.state === 'unavailable' || id === null || id === undefined || (!force && id === this._id)) return;
    this._id = id;
    const entity = this._entity;
    try {
      const r = await this._hass.callWS({ type: 'call_service', domain: 'senz_local', service: 'get_schedule', target: { entity_id: entity }, return_response: true });
      if (entity !== this._entity) return;
      const raw = r.response[entity].programs, old = this._programs;
      this._programs = {};
      for (const p of [1, 2, 3]) this._programs[p] = readProgram(raw[p]);
      this._loadError = '';
      this._rebase(old);
      if (this._open === 'prog' && !this._edit) this._openProgram(this._a.program || 1);
    } catch (e) {
      this._loadError = e?.message || 'The programs could not be read.';
    }
    this._draw();
  }
  async _loadHistory() {
    const id = this._other('sensor');
    if (!id || Date.now() - (this._historyAt || 0) < 3e5) return;
    this._historyAt = Date.now();
    const { day } = this._clock();
    try {
      const r = await this._hass.callWS({ type: 'history/history_during_period', start_time: new Date(Date.now() - 864e5).toISOString(), end_time: new Date().toISOString(), entity_ids: [id], minimal_response: true, no_attributes: true });
      this._history = (r[id] || []).map(x => ({ c: this._clock((x.lu ?? x.lc) * 1000), v: parseFloat(x.s) })).filter(x => x.c.day === day).map(x => [x.c.m, x.v]);
      this._historyDay = day;
    } catch { this._history = []; }
    this._draw();
  }

  /* ---- commands ---- */
  async _do(service, data = {}, domain = 'senz_local', entity = this._entity) {
    if (this._busy) return false;
    this._busy = true; this._error = '';
    this._draw();
    try {
      await this._hass.callWS({ type: 'call_service', domain, service, service_data: data, target: { entity_id: entity } });
      return true;
    } catch (e) {
      this._error = e?.message || 'That did not work.';
      return false;
    } finally {
      this._busy = false;
      this._draw();
    }
  }
  /* Several taps on −/+ become one command. */
  _later(send) {
    clearTimeout(this._wait);
    this._wait = setTimeout(async () => {
      if (this._busy) { this._later(send); return; }
      const wish = this._wish;
      await send();
      if (this._wish === wish) { this._wish = null; this._draw(); }
    }, 900);
  }
  _sendTarget(v) {
    const a = this._a, k = this._status().k;
    if (k === 'holiday') return this._do('set_holiday', this._holidayData({ first: a.holiday_first_day, last: a.holiday_last_day, v, home: a.holiday_return_time }));
    // In program mode a change lasts until the next event; only a program that keeps one temperature is held.
    if (k === 'boost' || k === 'manual' || (this._programs?.[a.program] && !this._next())) return this._do('set_temperature', { temperature: v }, 'climate');
    return this._do('set_temporary', { temperature: v });
  }
  _holidayData(h) { return { first_day: h.first, last_day: h.last, temperature: h.v, ...(h.home ? { return_time: h.home } : {}) }; }
  get _boostTemperature() { return this._boostWish ?? this._limit(this._a.boost_temperature ?? 25, 0); }
  get _boostKey() { return `senz-local-boost-minutes:${this._entity}`; }
  get _boostMinutes() {
    if (!this._minutes) { try { this._minutes = +localStorage.getItem(this._boostKey); } catch { /* private window */ } }
    return this._minutes || this._a.boost_minutes || 60;
  }
  set _boostMinutes(m) { this._minutes = m; try { localStorage.setItem(this._boostKey, m); } catch { /* private window */ } }

  /* ---- editing a program: {p, draft, days, rows, base, sel, err} ---- */
  get _kind() { return this._large ? 'times' : 'periods'; }
  _rows(days) {
    const e = this._edit, x = e.draft[days[0]];
    e.days = new Set(days); e.err = ''; e.kind = this._kind;
    e.sel = clamp(e.sel || 0, 0, x.length - 1);
    if (e.kind === 'periods') {
      const m = merge(x);
      e.base = Math.min(...m.map(q => q.v));
      e.rows = segs(m).filter(q => q.v !== e.base);
    } else e.rows = clone(x);
  }
  _fresh(p) {
    this._edit = { p, draft: clone(this._programs[p]), sel: 0 };
    this._rows(groups(this._edit.draft).find(g => g.days.includes(this._clock().wd)).days);
  }
  _openProgram(p) { if (!this._programs) { this._edit = null; return; } if (this._drafts[p]) this._edit = this._drafts[p]; else this._fresh(p); }
  _keep() { const e = this._edit; if (e) this._drafts[e.p] = this._dirty().length ? e : null; }
  _build() {
    const e = this._edit;
    let r;
    if (e.kind === 'periods') {
      const a = [...e.rows].sort((x, y) => x.from - y.from);
      for (const x of a) if (x.to <= x.from) return { err: `${tt(x.from)}–${tt(x.to)}: the end must be after the start.` };
      for (let i = 1; i < a.length; i++) if (a[i].from < a[i - 1].to) return { err: `The periods starting ${tt(a[i - 1].from)} and ${tt(a[i].from)} overlap.` };
      r = [];
      let t = 0;
      for (const x of a) { if (x.from > t) r.push({ t, v: e.base }); r.push({ t: x.from, v: x.v }); t = x.to; }
      if (t < DAY) r.push({ t, v: e.base });
      r = merge(r);
    } else r = clone(e.rows);
    return r.length > SLOTS ? { err: `The thermostat holds ${SLOTS} changes a day. This needs ${r.length}.` } : { r };
  }
  _sync() {
    const e = this._edit, b = this._build();
    e.err = b.err || ''; e.msg = '';
    if (b.r) for (const d of e.days) e.draft[d] = clone(b.r);
  }
  _dirty(e = this._edit, programs = this._programs) {
    return [0, 1, 2, 3, 4, 5, 6].filter(d => !same(merge(e.draft[d]), merge(programs[e.p][d])));
  }
  /* The programs changed elsewhere: days not edited here take the new times. */
  _rebase(old) {
    if (!old) return;
    for (const e of new Set([this._edit, ...Object.values(this._drafts)])) {
      if (!e) continue;
      const dirty = this._dirty(e, old);
      for (let d = 0; d < 7; d++) if (!dirty.includes(d)) e.draft[d] = clone(this._programs[e.p][d]);
      if (e.err) continue;
      const keep = this._edit, msg = e.msg, days = [...e.days];
      this._edit = e;
      this._rows(days.every(d => same(e.draft[d], e.draft[days[0]])) ? days : [days[0]]);
      e.msg = msg;
      this._edit = keep;
    }
  }
  async _save() {
    const e = this._edit, days = this._dirty();
    if (e.err || !days.length) return;
    for (const g of groups(e.draft)) {
      const part = g.days.filter(d => days.includes(d));
      if (!part.length) continue;
      if (!await this._do('set_schedule', { program: e.p, days: part.map(d => KEYS[d]), events: g.e.map(x => ({ time: tt(x.t), temperature: x.v })) })) return;
      for (const d of part) this._programs[e.p][d] = clone(g.e);
    }
    e.msg = `Saved ${dayNames(days)}`;
    this._draw();
  }

  /* ---- actions ---- */
  _click(event) {
    const b = event.target.closest('[data-a]');
    if (!b || b.disabled) return;
    const [a, ...r] = b.dataset.a.split(':');
    this._acts[a](...r);
    this._draw();
  }
  _input(event) {
    const x = event.target.dataset?.i, v = event.target.value;
    if (!x || !v) return;
    const [a, i] = x.split(':'), e = this._edit;
    if (a === 'first' || a === 'last' || a === 'home') this._holiday[a] = v;
    else { e.rows[i][a] = a === 'to' ? mins(v) || DAY : mins(v); this._sync(); }
    this._draw();
  }
  _newHoliday() {
    const a = this._a, t = this._clock().day;
    this._holiday = a.holiday_first_day && a.holiday_last_day >= t
      ? { first: a.holiday_first_day, last: a.holiday_last_day, v: a.holiday_temperature, home: a.holiday_return_time }
      : { first: plus(t, 1), last: plus(t, 7), v: this._limit(15, 0), home: null };
  }
  _acts = {
    open: k => {
      if (this._open === 'prog') this._keep();
      this._open = this._open === k ? null : k;
      this._error = '';
      if (this._open === 'hol') this._newHoliday();
      if (this._open === 'prog') { this._openProgram(this._a.program || 1); if (this._edit) this._edit.msg = ''; }
    },
    close: () => { if (this._open === 'prog') this._keep(); this._open = null; this._error = ''; },
    retry: () => { this._loadError = ''; this._load(true); },
    off: () => { this._stopWait(); this._do(this._state.state === 'off' ? 'turn_on' : 'turn_off', {}, 'climate'); },
    back: () => { this._stopWait(); this._do('set_hvac_mode', { hvac_mode: 'auto' }, 'climate'); },
    target: d => {
      if (this._target === null || this._target === undefined) return;
      this._wish = this._limit(this._target, +d);
      this._later(() => this._sendTarget(this._wish));
    },
    boost: () => this._boost(this._boostMinutes),
    go: m => { this._boostMinutes = +m; this._boost(+m); },
    boostoff: () => { this._stopWait(); this._do('set_preset_mode', { preset_mode: 'none' }, 'climate'); },
    bv: d => {
      this._boostWish = this._limit(this._boostTemperature, +d);
      if (this._status().k === 'boost') { this._wish = this._boostWish; this._later(async () => { if (await this._sendTarget(this._wish)) this._boostWish = null; }); }
    },
    bm: m => { this._boostMinutes = +m; if (this._status().k === 'boost') this._boost(+m); },
    hv: d => { this._holiday.v = this._limit(this._holiday.v, +d); },
    home: () => { this._holiday.home = this._holiday.home ? null : '16:00'; },
    quick: q => {
      const { day, wd } = this._clock(), h = this._holiday;
      if (q === 'we') { h.first = plus(day, (4 - wd + 7) % 7); h.last = plus(h.first, 2); } else { if (h.first < day) h.first = day; h.last = plus(h.first, q - 1); }
    },
    holset: async () => { if (await this._do('set_holiday', this._holidayData(this._holiday))) { this._open = null; this._draw(); } },
    holoff: async () => { if (await this._do('clear_holiday')) { this._open = null; this._draw(); } },
    prog: p => { this._keep(); this._openProgram(+p); this._edit.msg = ''; },
    use: async () => {
      const e = this._edit;
      if (await this._do('select_option', { option: `Program ${e.p}` }, 'select', this._other('select'))) { e.msg = `Program ${e.p} is now in use`; this._draw(); }
    },
    grp: g => { if (!this._edit.err) this._rows(g.split('.').map(Number)); },
    day: d => {
      const e = this._edit;
      d = +d;
      if (e.err) return;
      if (!e.days.has(d)) { e.days.add(d); this._sync(); } else if (e.days.size > 1) { e.days.delete(d); e.draft[d] = clone(this._programs[e.p][d]); }
    },
    rv: (i, d) => { const r = this._edit.rows[i]; r.v = this._limit(r.v, +d); this._edit.sel = +i; this._sync(); },
    base: d => { this._edit.base = this._limit(this._edit.base, +d); this._sync(); },
    sel: i => { this._edit.sel = +i; },
    del: i => {
      const e = this._edit;
      if (e.kind === 'times' && !+i) { e.rows.shift(); e.rows[0].t = 0; } else e.rows.splice(i, 1);
      e.sel = Math.max(0, i - 1);
      this._sync();
    },
    add: () => {
      /* In the middle of the longest stretch without one. */
      const e = this._edit, a = [...e.rows].sort((x, y) => x.from - y.from);
      let t = 0, g = { n: 0, t: 0 };
      for (const x of [...a, { from: DAY, to: DAY }]) { if (x.from - t > g.n) g = { n: x.from - t, t }; t = Math.max(t, x.to); }
      const length = clamp(Math.floor(g.n / 30) * 15, 15, 120), from = clamp(Math.round((g.t + (g.n - length) / 2) / 15) * 15, 0, DAY - length);
      e.rows.push({ from, to: from + length, v: this._limit(Math.max(e.base + 3, ...e.rows.map(x => x.v)), 0) });
      this._sync();
    },
    split: () => {
      const e = this._edit, s = segs(e.rows)[e.sel];
      e.rows.splice(e.sel + 1, 0, { t: Math.round((s.from + s.to) / 30) * 15, v: this._limit(s.v, s.v > 21 ? -6 : 6) });
      e.sel++;
      this._sync();
    },
    discard: () => {
      const { p, days } = this._edit, x = this._programs[p], d = [...days];
      this._drafts[p] = null;
      this._fresh(p);
      this._rows(d.every(y => same(x[y], x[d[0]])) ? d : [d[0]]);
    },
    save: () => { this._save(); },
  };
  _stopWait() { clearTimeout(this._wait); this._wish = null; }
  async _boost(minutes) {
    this._stopWait();
    if (await this._do('boost', { temperature: this._boostTemperature, minutes })) { this._boostWish = null; this._draw(); }
  }
  _moveEdge(i, t) {
    const r = this._edit.rows;
    const low = r[i - 1].t + 15, high = (r[i + 1]?.t ?? DAY) - 15;
    if (low > high) return;
    r[i].t = clamp(t, low, high);
    this._sync();
    this._draw();
  }
  _drag(event) {
    const h = event.target.closest('[data-drag]');
    if (!h) return;
    event.preventDefault();
    h.focus();
    const i = +h.dataset.drag, box = h.parentNode.getBoundingClientRect(), e = this._edit;
    if (e.sel !== i && e.sel !== i - 1) { e.sel = i; this._draw(); }
    const move = m => { if (this._edit === e) this._moveEdge(i, Math.round((m.clientX - box.left) / box.width * 96) * 15); };
    const up = () => { removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); };
    addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
  }
  _key(event) {
    const h = event.target.closest?.('[data-drag]'), d = { ArrowLeft: -15, ArrowDown: -15, ArrowRight: 15, ArrowUp: 15 }[event.key];
    if (!h || !d) return;
    event.preventDefault();
    this._moveEdge(+h.dataset.drag, this._edit.rows[h.dataset.drag].t + d);
  }

  /* ---- views ---- */
  _draw() {
    if (!this._hass) return;
    this.toggleAttribute('dark', !!this._hass.themes?.darkMode);
    if (this._edit && this._edit.kind !== this._kind) { const d = [...this._edit.days]; this._rows(d.every(x => same(this._edit.draft[x], this._edit.draft[d[0]])) ? d : [d[0]]); }
    const card = this.shadowRoot.querySelector('ha-card');
    const box = document.createElement('template');
    box.innerHTML = this._view();
    const next = box.content.firstElementChild, now = card.firstElementChild;
    if (now) morph(now, next, this.shadowRoot.activeElement); else card.append(next);
  }
  get _name() { return esc(this._config.name || this._a.friendly_name || 'Floor heating'); }
  get _off() { return this._busy ? 'disabled' : ''; }
  /* A boost would end a holiday for good, so it waits until the holiday is over. */
  get _boostOff() { return this._status().k === 'holiday' ? 'disabled title="End the holiday before a boost"' : this._off; }
  _view() {
    const st = this._state;
    const note = (title, text) => `<div class="card"><div class="row"><span class="ic">${I('heating-coil')}</span><div class="grow"><div class="b1">${title}</div><div class="b2">${text}</div></div></div></div>`;
    if (!this._entity) return note('Floor heating', 'Set up the SENZ WIFI Local integration first.');
    if (!st) return note(esc(this._entity), 'This entity does not exist.');
    if (st.state === 'unavailable' || st.state === 'unknown') return note(this._name, 'Waiting for the thermostat. After a restart this can take a few minutes.');
    return this._large ? this._viewLarge() : this._viewCompact();
  }
  _errorLine() { return this._error ? `<div class="err" role="alert">${esc(this._error)}</div>` : ''; }
  _backButton(k) { return k === 'manual' || k === 'temporary' ? B('back', `${I('restart', 's')}Back to Program ${this._a.program ?? ''}`, 'btn', this._off) : ''; }
  _viewCompact() {
    const a = this._a, s = this._status(), o = this._open, p = this._programs?.[a.program], { m, wd } = this._clock(), off = s.k === 'off';
    const planned = a.holiday_first_day && a.holiday_last_day;
    return `<div class="card col">
<div class="row"><span class="ic ${s.c}">${I(s.k === 'boost' ? 'fire' : s.k === 'holiday' ? 'palm-tree' : 'heating-coil')}</span>
<div class="grow"><div class="b1">${this._name}</div><div class="b2">${deg(a.current_temperature)} · ${esc(s.s)}</div></div>${B('off', I('power'), 'ib', `aria-label="${off ? 'Turn on' : 'Turn off'}" ${off ? '' : 'style="color:var(--pri)"'} ${this._off}`)}</div>
${off ? '' : step('target', `${deg(this._target)}${this._heating ? ' <span class="b2">heating</span>' : ''}`, 'Target temperature')}
${this._backButton(s.k)}
${off || s.k === 'holiday' || !p ? '' : `<div>${bar(p[wd], m, 'thin')}${axis}</div>`}
<div class="mchips">
<div class="mchip ${s.k === 'boost' ? 'fire' : ''} ${o === 'boost' ? 'open' : ''}">${s.k === 'boost' ? B('boostoff', I('close', 's') + esc(s.end), '', `aria-label="Stop boost" ${this._off}`) : B('boost', `${I('fire', 's')}Boost`, '', this._boostOff)}${B('open:boost', I('tune-variant', 's'), 'more', 'aria-label="Boost settings"')}</div>
<div class="mchip ${planned ? 'sea' : ''} ${o === 'hol' ? 'open' : ''}">${B('open:hol', I('palm-tree', 's') + (planned ? span(a.holiday_first_day, a.holiday_last_day) : 'Holiday'))}</div>
<div class="mchip ${o === 'prog' ? 'open' : ''}">${B('open:prog', `${I('calendar-edit', 's')}Program`)}</div></div>
${o ? '<hr>' : ''}
${o === 'boost' ? this._viewBoost(s) : o === 'hol' ? this._viewHoliday() : o === 'prog' ? this._viewEditor() : ''}${this._errorLine()}</div>`;
  }
  _viewBoost(s) {
    return `<div><span class="lab">Temperature</span>${step('bv', deg(this._boostTemperature), 'Boost temperature')}</div>
<div><span class="lab">Duration</span><div class="chips">${[30, 60, 90, 120, 180, 240].map(m => B(`bm:${m}`, m < 60 ? `${m} min` : `${m / 60} h`, `chip ${this._boostMinutes === m ? 'on' : ''}`, this._off)).join('')}</div></div>
${s.k === 'boost' ? B('boostoff', 'Stop boost', 'btn', this._off) : B('boost', 'Start boost', 'btn f', this._boostOff)}`;
  }
  _viewHoliday() {
    const h = this._holiday, a = this._a, { day } = this._clock(), planned = a.holiday_first_day && a.holiday_last_day, active = a.preset_mode === 'holiday';
    const bad = h.last < h.first ? 'The last day is before the first day.' : h.last < day ? 'The last day has already passed.' : '';
    return `${planned ? `<div class="row"><span class="ic sea">${I('palm-tree')}</span><div class="grow"><div class="b1">${span(a.holiday_first_day, a.holiday_last_day)}</div><div class="b2">${deg(a.holiday_temperature)}${a.holiday_return_time ? `, home at ${esc(a.holiday_return_time)}` : ''}, ${active ? 'active now' : 'planned'}</div></div></div>` : ''}
${this._large ? `<div class="chips">${[['Weekend', 'we'], ['1 week', 7], ['2 weeks', 14]].map(([n, q]) => B(`quick:${q}`, n, 'chip')).join('')}</div>` : ''}
<div class="row"><label class="grow"><span class="lab">First day</span><input class="in" type="date" data-i="first" value="${esc(h.first)}" min="${h.first < day ? h.first : day}"></label><label class="grow"><span class="lab">Last day</span><input class="in" type="date" data-i="last" value="${esc(h.last)}" min="${day}"></label></div>
${bad ? `<div class="err">${bad}</div>` : ''}<div><span class="lab">Temperature while away</span>${step('hv', deg(h.v), 'Holiday temperature')}</div>
<div class="row"><div class="grow"><div class="b1">Return time</div><div class="b2">${h.home ? 'Holiday ends then, so the floor starts to warm up' : 'Holiday ends after the last day'}</div></div>${h.home ? `<input class="in" style="width:104px" type="time" value="${esc(h.home)}" data-i="home" aria-label="Return time">` : ''}${B('home', '', `sw ${h.home ? 'on' : ''}`, `role="switch" aria-checked="${!!h.home}" aria-label="Set a return time"`)}</div>
<div class="row">${planned ? B('holoff', active ? 'End holiday' : 'Cancel holiday', 'btn grow', this._off) : ''}${B('holset', planned ? 'Update' : 'Set holiday', 'btn s grow', bad ? 'disabled' : this._off)}</div>`;
  }
  _viewEditor() {
    const e = this._edit;
    if (!e) return this._loadError ? `<div class="err">${esc(this._loadError)}</div>${B('retry', 'Try again', 'btn')}` : '<div class="b2">Loading the programs…</div>';
    const active = this._a.program, d = this._dirty(), days = [...e.days];
    const now = e.days.has(this._clock().wd) && e.p === active ? this._clock().m : null;
    const body = e.kind === 'periods' ? `<div>${bar(e.draft[days[0]], now)}${axis}</div>
${e.rows.map((r, i) => `<div class="per"><input class="in" type="time" data-i="from:${i}" value="${tt(r.from)}" aria-label="Warm from"><span class="b2">to</span><input class="in" type="time" data-i="to:${i}" value="${tt(r.to % DAY)}" aria-label="Warm until">${B(`del:${i}`, I('delete-outline'), 'ib', 'aria-label="Remove this period"')}${step(`rv:${i}`, deg(r.v), 'Temperature in this period')}</div>`).join('')}
${B('add', `${I('plus', 's')}Add warm period`, 'btn', e.rows.length > 2 ? 'disabled' : '')}
<div class="row"><span class="b1 grow">${e.rows.length ? 'Rest of the day' : 'All day'}</span>${step('base', deg(e.base), 'Temperature for the rest of the day')}</div>` : this._timeline();
    return `<div class="chips">${[1, 2, 3].map(p => B(`prog:${p}`, `Program ${p}${p === active ? ' ✓' : ''}`, `chip ${e.p === p ? 'on' : ''}`)).join('')}</div>
<div class="chips">${groups(e.draft).map(g => B(`grp:${g.days.join('.')}`, dayNames(g.days), `chip ${same(g.days, [...e.days].sort()) ? 'on' : ''}`)).join('')}</div>
${body}
<div><span class="lab">Days to change</span><div class="days">${D.map((n, x) => B(`day:${x}`, n, e.days.has(x) ? 'on' : '', `aria-pressed="${e.days.has(x)}"`)).join('')}</div></div>
<div aria-live="polite">${e.err ? `<div class="err">${e.err}</div>` : d.length ? `<div class="b2">Will change ${dayNames(d)} in Program ${e.p}.${this._state.state === 'heat' ? ' The thermostat may go back to its program when you save.' : ''}</div>` : e.msg ? `<div class="ok">${e.msg}</div>` : ''}</div>
${d.length || e.err ? `<div class="row">${B('discard', 'Discard', 'btn grow', this._off)}${B('save', this._busy ? 'Saving…' : 'Save', 'btn p grow', e.err ? 'disabled' : this._off)}</div>` : e.p !== active && this._other('select') ? B('use', 'Use this program', 'btn p', this._off) : ''}`;
  }
  _timeline() {
    const e = this._edit, sg = segs(e.rows), i = e.sel = clamp(e.sel, 0, sg.length - 1), r = sg[i];
    return `<div><div class="tl">${sg.map((s, j) => B(`sel:${j}`, s.to - s.from >= (s.v % 1 ? 180 : 110) ? deg(s.v) : '', `sg ${j === i ? 'on' : ''}`, `style="left:${s.from / 14.4}%;width:${(s.to - s.from) / 14.4}%;background:${heat(s.v)}" aria-label="${tt(s.from)} to ${tt(s.to)}, ${deg(s.v)}"`)).join('')}
${e.rows.slice(1).map((x, j) => `<div class="h" data-drag="${j + 1}" role="slider" tabindex="0" aria-label="Time of change ${j + 1}" aria-valuemin="0" aria-valuemax="${DAY}" aria-valuenow="${x.t}" aria-valuetext="${tt(x.t)}" style="left:${x.t / 14.4}%">${j === i || j + 1 === i ? `<em style="transform:translateX(${j === i ? -12 : -88}%)">${tt(x.t)}</em>` : ''}</div>`).join('')}</div>${axis}</div>
<div class="row"><div class="grow"><div class="b1">${tt(r.from)}–${tt(r.to)}</div><div class="b2">Tap a block, drag its edges</div></div>${step(`rv:${i}`, deg(r.v), 'Temperature in this block')}</div>
<div class="row">${B('split', `${I('content-cut', 's')}Split`, 'btn grow', e.rows.length >= SLOTS || r.to - r.from < 30 ? 'disabled' : '')}${B(`del:${i}`, `${I('delete-outline', 's')}Remove`, 'btn grow', e.rows.length < 2 ? 'disabled' : '')}</div>`;
  }
  _viewLarge() {
    const a = this._a, s = this._status(), o = this._open, off = s.k === 'off', planned = a.holiday_first_day && a.holiday_last_day;
    if (o === 'prog' || o === 'hol') {
      return `<div class="card large col"><div class="row">${B('close', I('chevron-left'), 'ib', 'aria-label="Back"')}<span class="grow" style="font-size:20px;font-weight:500">${o === 'prog' ? 'Edit programs' : 'Holiday'}</span></div>${o === 'prog' ? this._viewEditor() : this._viewHoliday()}${this._errorLine()}</div>`;
    }
    this._loadHistory();
    return `<div class="card large"><div class="main col"><div class="col">
<div class="row" style="align-items:flex-start"><div class="grow"><div class="b2">${this._name}</div><div class="huge">${deg(a.current_temperature)}</div></div>${off ? '' : step('target', `<span style="font-size:22px">${deg(this._target)}</span>`, 'Target temperature')}</div>
<div class="b1" ${s.c === 'sea' || s.c === 'fire' ? `style="color:var(--${s.c})"` : ''}>${esc(s.s)}${this._heating && a.hvac_action !== 'preheating' ? ', heating' : ''}</div>
<div>${this._graph()}</div></div>
<div class="col">${this._errorLine()}${this._backButton(s.k)}
<div class="row"><span class="b1 grow">Boost to</span>${step('bv', deg(this._boostTemperature), 'Boost temperature')}</div>
<div class="tiles">${s.k === 'boost' ? B('boostoff', `${I('close')}Stop boost, ends ${esc(s.end)}`, 'tile fire full', this._off) : [30, 60, 120, 240].map(m => B(`go:${m}`, I('fire') + (m < 60 ? `${m} min` : `${m / 60} h`), 'tile', this._boostOff)).join('')}
${B('open:prog', `${I('calendar-edit')}Program ${a.program ?? ''}`, 'tile two')}${B('open:hol', I('palm-tree') + (planned ? span(a.holiday_first_day, a.holiday_last_day) : 'Holiday'), `tile ${planned ? 'sea' : ''}`)}${B('off', I('power') + (off ? 'Turn on' : 'Turn off'), 'tile', this._off)}</div></div></div></div>`;
  }
  _graph() {
    const a = this._a, { m, wd, day } = this._clock(), e = this._programs?.[a.program]?.[wd];
    const points = (this._historyDay === day ? this._history : []).filter(x => x[0] <= m);
    if (points.length && a.current_temperature) points.push([m, a.current_temperature]);
    const all = [...points.map(x => x[1]).filter(v => !Number.isNaN(v)), ...(e || []).map(x => x.v)];
    if (!all.length) return '';
    const lo = Math.floor(Math.min(...all)) - 1, hi = Math.ceil(Math.max(...all)) + 1, Y = v => (hi - v) / (hi - lo) * 150, X = t => t / 1.44;
    const runs = [[]];
    for (const p of points) if (Number.isNaN(p[1])) runs.push([]); else runs[runs.length - 1].push(p);
    const lines = runs.filter(r => r.length > 1).map(r => ({ d: r.map(([t, v], i) => `${i ? 'L' : 'M'}${X(t).toFixed(1)} ${Y(v).toFixed(1)}`).join(''), from: X(r[0][0]), to: X(r[r.length - 1][0]) }));
    const plan = e ? segs(e).map((s, i) => `${i ? 'L' : 'M'}${X(s.from)} ${Y(s.v)}L${X(s.to)} ${Y(s.v)}`).join('') : '';
    const marks = e ? [...new Set(e.map(x => x.v))].sort((x, y) => y - x).filter((v, i, l) => !i || Y(v) - Y(l[i - 1]) > 18) : [];
    return `<div class="gr"><svg viewBox="0 0 1000 150" preserveAspectRatio="none" role="img" aria-label="Floor temperature today, with the program">${lines.map(l => `<path d="${l.d}L${l.to} 150L${l.from} 150Z" fill="var(--fire-bg)"/>`).join('')}<path d="${plan}" fill="none" stroke="var(--dim)" stroke-width="2" stroke-dasharray="5 4" vector-effect="non-scaling-stroke"/>${lines.map(l => `<path d="${l.d}" fill="none" stroke="var(--fire)" stroke-width="3" vector-effect="non-scaling-stroke"/>`).join('')}</svg>${marks.map(v => `<i style="top:calc(${Y(v) / 1.5}% - 11px)">${deg(v)}</i>`).join('')}</div>${axis}<div class="b2" style="margin-top:4px">${lines.length ? 'Solid: measured. ' : ''}${e ? `Dashed: Program ${a.program}.` : ''}</div>`;
  }
};

(window.customCards = window.customCards || []).push({
  type: 'senz-local-card',
  name: 'SENZ floor thermostat',
  description: 'Temperature, boost, holiday and program editing for a Raychem SENZ WIFI thermostat.',
  preview: true,
});

/* This file can run before Home Assistant puts its own element registry and
   HTMLElement in place of the browser's. A card made before that is lost, so
   wait for Home Assistant's own element. The timer is for if that is renamed. */
Promise.race([
  customElements.whenDefined('home-assistant'),
  new Promise(done => { setTimeout(done, 10000); }),
]).then(() => {
  if (!window.customElements.get('senz-local-card')) window.customElements.define('senz-local-card', makeCard());
});
