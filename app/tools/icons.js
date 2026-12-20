// Иконка и заставка приложения: node tools/icons.js (из папки app)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const RES = path.join(__dirname, '..', 'android/app/src/main/res');
const FONT = path.join(__dirname, '..', '..', 'src/fonts/Manrope-normal-800-latin.woff2');
const BG = '#3e5230', SUN = '#a7b64a', MOON = '#6f9a8a';
// передний план адаптивной иконки, 108×108 dp; безопасная зона — круг r=33 в центре
const FG = `<circle cx="77" cy="34" r="15" fill="${SUN}"/><circle cx="47" cy="29" r="5.5" fill="${MOON}"/>
<text x="51" y="82" text-anchor="middle" font-family="M" font-weight="800" font-size="56" fill="#fff">ñ</text>`;
const css = `@font-face{font-family:M;src:url(data:font/woff2;base64,${fs.readFileSync(FONT).toString('base64')}) format('woff2')}html,body{margin:0;background:transparent}svg{display:block}`;
const svg = (w, h, inner, vb) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="${vb}">${inner}</svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  async function shot(file, w, h, body){
    await p.setViewportSize({width: w, height: h});
    await p.setContent(`<style>${css}</style>${body}`); await p.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(file), {recursive: true});
    await p.screenshot({path: file, omitBackground: true, clip: {x: 0, y: 0, width: w, height: h}});
  }
  const D = {mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4};
  for (const [d, k] of Object.entries(D)) {
    const f = Math.round(108 * k), l = Math.round(48 * k), dir = `${RES}/mipmap-${d}`;
    await shot(`${dir}/ic_launcher_foreground.png`, f, f, svg(f, f, FG, '0 0 108 108'));
    // старые лаунчеры: квадрат со скруглением и круг; содержимое — центр 72 dp адаптивной иконки
    await shot(`${dir}/ic_launcher.png`, l, l, svg(l, l, `<clipPath id="c"><rect x="18" y="18" width="72" height="72" rx="16"/></clipPath><g clip-path="url(#c)"><rect width="108" height="108" fill="${BG}"/>${FG}</g>`, '18 18 72 72'));
    await shot(`${dir}/ic_launcher_round.png`, l, l, svg(l, l, `<clipPath id="c"><circle cx="54" cy="54" r="36"/></clipPath><g clip-path="url(#c)"><rect width="108" height="108" fill="${BG}"/>${FG}</g>`, '18 18 72 72'));
  }
  // заставка: те же размеры, что у шаблона Capacitor
  for (const dir of fs.readdirSync(RES).filter(x => x.startsWith('drawable'))) {
    const f = `${RES}/${dir}/splash.png`; if (!fs.existsSync(f)) continue;
    const buf = fs.readFileSync(f), w = buf.readUInt32BE(16), h = buf.readUInt32BE(20), s = Math.min(w, h) * 0.62;
    await shot(f, w, h, `<div style="width:${w}px;height:${h}px;background:${BG};display:flex;align-items:center;justify-content:center">${svg(s, s, FG, '0 0 108 108')}</div>`);
  }
  await b.close();
  fs.writeFileSync(`${RES}/values/ic_launcher_background.xml`, `<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">${BG}</color>\n</resources>\n`);
  console.log('icons ok');
})();
