"""Сборка книги из модуля tomoN.py: HTML для PDF (болотный стиль) и JSON для тренажёра.
Запуск: python3 build_book.py tomo1"""
import html, re, os, sys, json, importlib
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
M = importlib.import_module(sys.argv[1])

e = html.escape
md = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))
def tags(t):
    out = ""
    for x in [p.strip() for p in t.split(",") if p.strip()]:
        c = "lv" if x in ("B2", "C1") else "ar" if x == "AR" else "es" if x == "ES" else "chk" if "провер" in x else "st"
        out += f'<span class="tag {c}">{e(x)}</span>'
    return out
VAR = {"AR": '<span class="tag ar">вариант: Аргентина</span>', "ES": '<span class="tag es">вариант: Испания</span>'}

# Обложка: болотные «солнце» и «луна», расположение зависит от номера книги
POS = {1: (120, 178, 52, 158), 2: (22, 184, 98, 150), 3: (128, 160, 84, 200), 4: (74, 204, 130, 146)}
sx, sy, mx, my = POS.get(M.NUM, POS[1])
P = [f"""<section class="cover"><svg class="deco" viewBox="0 0 148 210" xmlns="http://www.w3.org/2000/svg">
<circle cx="{sx}" cy="{sy}" r="58" fill="#a7b64a"/><circle cx="{mx}" cy="{my}" r="17" fill="#6f9a8a"/>
</svg>
<div class="cv-top">Книга {M.NUM} из 4 · Español B2–C1</div><h1>{e(M.TITLE)}</h1>
<p class="cv-sub">{e(M.RU)}</p><p class="cv-sub2">{e(M.SUBTITLE)}</p>
<div class="cv-flags"><span>España</span><span>Argentina</span></div>
<p class="cv-foot">Лексика в живых фразах · образцы монологов · словечки и фразочки</p></section>"""]

# Как работать + содержание
P.append('<section class="page"><div class="part-head"><span>Как работать с книгой</span><h2 class="part">Одна тема — одна неделя</h2></div><ol class="steps">'
 '<li><b>День 1–2.</b> Лексика темы. Читайте каждую фразу вслух и сразу придумывайте свою, про себя.</li>'
 '<li><b>День 3.</b> Выражения для монолога. Закройте испанскую колонку и вспоминайте по русской.</li>'
 '<li><b>День 4.</b> Образец монолога: прочитайте, послушайте в тренажёре, перескажите за 2 минуты.</li>'
 '<li><b>День 5.</b> Ваш монолог по вопросам темы. Запишите себя и проверьте в тренажёре, какие выражения прозвучали.</li>'
 '<li><b>Каждый день.</b> 10 минут карточек в тренажёре: колоды этой книги и общие.</li></ol>'
 '<div class="legend">' + tags("AR") + " Аргентина · " + tags("ES") + " Испания · " + tags("B2") + tags("C1") + " уровень · без пометки — понятно везде</div>"
 '<h3>Содержание</h3><ol class="toc">' + "".join(f"<li><b>{e(t['title'])}</b> — {e(t['ru'])}</li>" for t in M.TOPICS)
 + f"<li><b>{e(M.IDIOMS_T)}</b></li><li><b>Словечки и фразочки</b></li><li><b>Грамматика: {e(M.GRAMMAR['title'].lower())}</b></li><li><b>На проверку</b></li></ol></section>")

for n, t in enumerate(M.TOPICS, 1):
    P.append(f'<section class="page"><div class="part-head"><span>Тема {n}</span><h2 class="part">{e(t["title"])}</h2><p class="ru-t">{e(t["ru"])}</p><p>{e(t["lead"])}</p></div>')
    for es, ru, items in t["vocab"]:
        P.append(f'<div class="blk"><div class="blk-h"><b>{e(es)}</b><span>{e(ru)}</span></div>')
        for w, tg, ex, tr in items:
            P.append(f'<div class="row"><div class="w">{e(w)} {tags(tg)}</div><div class="ex">{md(ex)}</div><div class="tr">{e(tr)}</div></div>')
        P.append("</div>")
    P.append("<div class='cl'><h3>Выражения для монолога</h3><table>" + "".join(f"<tr><td class='es'>{e(a)}</td><td class='ru'>{e(b)}</td></tr>" for a, b in t["expressions"]) + "</table></div>")
    x = t["text"]; badge = VAR.get(x["variant"], '<span class="tag st">нейтральный вариант</span>')
    ps = x["text"].split("\n\n")
    P.append(f'<div class="tx"><div class="keep"><div class="t-head"><span class="num">Образец монолога · тема {n}</span><h2>{e(x["title"])}</h2><p>{badge}</p></div><div class="text first"><p>{md(ps[0])}</p></div></div><div class="text cont">'
             + "".join(f"<p>{md(p)}</p>" for p in ps[1:]) + f"</div><p class='note'>{e(x['note'])}</p></div>")
    P.append("<div class='qq'><h3>Ваши монологи</h3><ol class='q'>" + "".join(f"<li>{e(q)}</li>" for q in t["questions"]) + "</ol></div></section>")

P.append(f'<section class="page"><div class="part-head"><span>Фразеология</span><h2 class="part">{e(M.IDIOMS_T)}</h2><p>Устойчивые выражения: каждое — в примере, который можно сказать в жизни.</p></div>'
 "<table class='id'>" + "".join(f"<tr><td class='es'>{e(a)}</td><td><div class='ru'>{e(b)}</div><div class='ex'>{md(c)}</div></td></tr>" for a, b, c in M.IDIOMS) + "</table></section>")

P.append('<section class="page"><div class="part-head"><span>Рубрика</span><h2 class="part">Словечки и фразочки</h2><p>Слова, которыми приятно щегольнуть, и фразы, без которых не обходится ни один разговор.</p></div>')
P.append("<div class='blk'><div class='blk-h'><b>Вкусные слова</b><span>чтобы звучать на C1</span></div>" + "".join(f"<div class='row'><div class='w'>{e(w)} {tags(tg)} <span class='tr'>— {e(ru)}</span></div><div class='ex'>{md(ex)}</div></div>" for w, tg, ru, ex in M.WORDS) + "</div>")
P.append("<div class='blk'><div class='blk-h'><b>Фразы на каждый день</b><span>разговорное</span></div>" + "".join(f"<div class='row'><div class='w'>{e(w)} <span class='tr'>— {e(ru)}</span></div><div class='ex'>{md(ex)}</div></div>" for w, ru, ex in M.DAILY) + "</div></section>")

G = M.GRAMMAR
P.append(f'<section class="page"><div class="part-head"><span>Грамматика</span><h2 class="part">{e(G["title"])}</h2><p>{e(G["intro"])}</p></div>')
for t, d, exs in G["rules"]:
    P.append(f"<div class='gr'><h3>{e(t)}</h3><p>{e(d)}</p><ul>" + "".join(f"<li>{md(x)}</li>" for x in exs) + "</ul></div>")
P.append("<div class='drill-w'><h3>Упражнение</h3><p class='note'>Составьте фразу вслух. Ответ набран светлым: проверьте себя после.</p><ol class='drill'>" + "".join(f"<li>{e(a)} → <span class='ans'>{e(b)}</span></li>" for a, b in G["drill"]) + "</ol></div></section>")

P.append('<section class="page"><div class="part-head"><span>Проверка</span><h2 class="part">На проверку</h2><p>Аргентинскую лексику я сверял по «Словарю американизмов» Ассоциации академий испанского языка (ASALE), а все испанские слова книги прошли проверку орфографическими словарями Испании и Аргентины. Здесь — то, что осталось под вопросом или было заменено после сверки.</p></div><table class="id">'
 + "".join(f"<tr><td class='es'>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in M.CHECK) + "</table></section>")

CSS = open(os.path.join(D, "fonts", "local.css")).read()
STYLE = """
@page{size:A5;margin:16mm 14mm}
:root{--ink:#1d2219;--soft:#5d6655;--acc:#3e5230;--acc2:#a7b64a;--moon:#6f9a8a;--line:#dde3cf;--tint:#eef1e4}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.6pt/1.45 Literata,serif;color:var(--ink)}
h1,h2,h3,.tag,.blk-h,.part-head span,.num,.cv-top,.w,.cv-flags span{font-family:Manrope,sans-serif}
b{font-weight:600}.page{break-before:page}
.cover{height:210mm;width:148mm;background:var(--acc);color:#fff;padding:22mm 16mm;display:flex;flex-direction:column;position:relative;overflow:hidden}
.cover>*{position:relative;z-index:2}.cover svg.deco{position:absolute;inset:0;z-index:1;width:100%;height:100%}
.cv-top{letter-spacing:.18em;text-transform:uppercase;font-weight:700;font-size:8.5pt;opacity:.9}
.cover h1{font-size:34pt;line-height:1.02;margin:14mm 0 4mm;font-weight:800}
.cv-sub{font:800 15pt/1.2 Manrope,sans-serif;margin:0 0 3mm}.cv-sub2{font-size:11pt;line-height:1.35;max-width:96mm;margin:0}
.cv-flags{margin-top:8mm;display:flex;gap:3mm}.cv-flags span{font-weight:700;font-size:9pt;border:1.5px solid #fff;border-radius:99px;padding:1.2mm 4mm}
.cv-foot{margin-top:auto;font-size:9.5pt;max-width:80mm;background:rgba(62,82,48,.85);border-radius:2mm;padding:1.5mm 3mm}
h2.part{font-size:18pt;line-height:1.1;margin:0 0 2mm;font-weight:800;color:var(--acc)}
.ru-t{font:800 11pt Manrope,sans-serif;color:var(--moon)!important;margin:0 0 1.5mm!important}
h3{break-after:avoid;font-size:10.5pt;margin:5mm 0 2mm;font-weight:800}
.part-head{border-bottom:2px solid var(--acc);padding-bottom:3mm;margin-bottom:4mm}
.part-head span{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;color:var(--soft);font-weight:700}.part-head p{margin:0;color:var(--soft)}
.legend{background:var(--tint);border-radius:3mm;padding:2mm 4mm;margin:3mm 0}
.toc li{margin:1.2mm 0}
.tag{display:inline-block;font-size:6.6pt;font-weight:700;padding:.25mm 1.6mm;border-radius:99px;margin-right:.8mm;vertical-align:1px;white-space:nowrap}
.tag.lv{background:var(--ink);color:#fff}.tag.st{background:var(--line);color:var(--ink)}.tag.es{background:#f6d7cf;color:#8f2d18}.tag.ar{background:#d5e6f5;color:#1d5486}.tag.chk{background:#f6e7b0;color:#6b4e00}
ol,ul{padding-left:5mm;margin:1mm 0}li{margin:1mm 0}
.blk{margin:0 0 4mm;border:1px solid var(--line);border-radius:3mm;overflow:hidden}
.blk-h{break-after:avoid;background:var(--tint);padding:1.8mm 3.5mm;display:flex;justify-content:space-between;align-items:baseline;gap:3mm}
.blk-h b{font-weight:800;font-size:11pt;color:var(--acc)}.blk-h span{color:var(--soft);font-size:8.5pt}
.row{padding:1.6mm 3.5mm;border-top:1px solid var(--line);break-inside:avoid}
.row .w{font-weight:700;font-size:9.2pt}.row .ex{font-style:italic}.row .ex b{color:var(--acc);font-style:italic}.tr{color:var(--soft);font-size:8.4pt;font-weight:400}
table{width:100%;border-collapse:collapse}td{vertical-align:top;padding:1.3mm 1.5mm;border-bottom:1px solid var(--line)}tr{break-inside:avoid}
td.es{font-weight:600;width:50%}td.ru{color:var(--soft)}table.id td.es{width:38%}table.id .ex{font-style:italic;font-size:8.8pt}table.id .ex b{color:var(--acc)}
.cl h3{margin-top:2mm}
.gr{break-inside:avoid;border-left:3px solid var(--acc);padding-left:3mm;margin-bottom:3mm}.gr p{margin:0 0 1mm}.gr li b{color:var(--acc)}
.drill-w{break-inside:avoid}.drill li{margin:.8mm 0}.ans{color:#9aa58e;font-style:italic}
.tx{margin-top:5mm}.keep{break-inside:avoid}.text.first{border-radius:0 3mm 0 0;padding-bottom:0}.text.cont{border-radius:0 0 3mm 0;padding-top:0}.text.first p{margin-bottom:0;padding-bottom:2mm}
.t-head{break-after:avoid;background:var(--acc);color:#fff;margin:0 0 3mm;padding:4mm 5mm;border-radius:3mm;position:relative;overflow:hidden}
.t-head::after{content:"";position:absolute;right:-9mm;top:-9mm;width:26mm;height:26mm;border-radius:50%;background:var(--acc2);opacity:.9}
.t-head>*{position:relative;z-index:1}.t-head h2{margin:1mm 0;font-size:16pt;font-weight:800}.t-head p{margin:0}
.t-head .num{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;opacity:.85;font-weight:700}.t-head .tag{background:#fff;color:var(--acc)}
.text{background:var(--tint);border-left:3px solid var(--acc2);padding:2mm 4mm;border-radius:0 3mm 3mm 0}
.text p{margin:2mm 0;text-align:justify;hyphens:auto;orphans:3;widows:3}.text b{color:var(--acc)}
.note{font-size:8.6pt;color:var(--soft);margin:2mm 0}.qq{break-inside:avoid}.q li{font-style:italic}
"""
open(os.path.join(D, f"{M.SLUG}.html"), "w").write(f"<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><title>{e(M.TITLE)}</title><style>{CSS}{STYLE}</style></head><body>{''.join(P)}</body></html>")
json.dump({k: getattr(M, k) for k in ["NUM", "SLUG", "TITLE", "RU", "SUBTITLE", "TOPICS", "IDIOMS_T", "IDIOMS", "WORDS", "DAILY", "GRAMMAR", "CHECK"]},
          open(os.path.join(D, f"{M.SLUG}.json"), "w"), ensure_ascii=False, indent=1)
print("ok", M.SLUG)
