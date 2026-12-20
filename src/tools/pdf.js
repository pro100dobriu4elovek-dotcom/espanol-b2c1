const { chromium } = require('playwright');
const [src, S0] = process.argv.slice(2); const S = S0 + "/";
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://'+src); await p.evaluate(() => document.fonts.ready);
  await p.addStyleTag({content:'@page{margin:0}'});
  await p.evaluate(()=>{document.querySelectorAll('body>section:not(.cover)').forEach(e=>e.style.display='none')});
  await p.pdf({ path: S+'c.pdf', format:'A5', printBackground:true, preferCSSPageSize:true, pageRanges:'1'});
  await p.reload(); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(()=>{document.querySelector('.cover').remove(); document.querySelector('section.page').style.breakBefore='auto'});
  await p.pdf({ path: S+'b.pdf', format:'A5', printBackground:true, preferCSSPageSize:true, displayHeaderFooter:true, headerTemplate:'<span></span>',
    footerTemplate:'<div style="width:100%;text-align:center;font:7pt sans-serif;color:#8a9480"><span class="pageNumber"></span></div>'});
  await b.close();
})();
