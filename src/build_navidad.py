import html, re, os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import navidad as N

e = html.escape
md = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))
def tags(t):
    out = ""
    for x in [p.strip() for p in t.split(",") if p.strip()]:
        c = "lv" if x in ("B2", "C1") else "ar" if x == "AR" else "es" if x == "ES" else "st"
        out += f'<span class="tag {c}">{e(x)}</span>'
    return out

P = []
P.append(f"""<section class="cover"><div class="cv-top">Мини-выпуск</div><h1>{e(N.TITLE)}</h1>
<p class="cv-sub">Праздники в Испании, Аргентине и России: лексика в живых фразах, поздравления, тосты и два образца монолога</p>
<div class="cv-flags"><span>España</span><span>Argentina</span><span>Россия</span></div>
<p class="cv-foot">Español B2–C1 · уровень B2–C1</p></section>""")

P.append('<section class="page"><div class="part-head"><span>Как работать</span><h2 class="part">Перед праздниками — за 5 дней</h2></div><ol class="steps">'
 '<li><b>День 1.</b> Лексика «Ёлка» и «Праздники». Прочитайте каждую фразу вслух, придумайте свою.</li>'
 '<li><b>День 2.</b> «Стол», «Русская зима», «Забавы». Опишите вслух свой новогодний стол.</li>'
 '<li><b>День 3.</b> Поздравления, тосты и грамматика пожеланий. Сделайте упражнение, напишите 3 поздравления друзьям.</li>'
 '<li><b>День 4.</b> Образец «Navidad en verano»: прочитайте и перескажите за 2 минуты.</li>'
 '<li><b>День 5.</b> Образец про Россию и ваш собственный монолог по вопросам в конце. Запишите себя.</li></ol>'
 '<div class="legend">' + tags("AR") + " Аргентина · " + tags("ES") + " Испания · " + tags("B2") + tags("C1") + " уровень · без пометки — понятно везде</div></section>")

P.append('<section class="page"><div class="part-head"><span>Часть 1</span><h2 class="part">Лексика в живых фразах</h2><p>Каждое слово — в предложении, которое можно сказать за праздничным столом.</p></div>')
for es, ru, items in N.VOCAB:
    P.append(f'<div class="blk"><div class="blk-h"><b>{e(es)}</b><span>{e(ru)}</span></div>')
    for w, t, ex, tr in items:
        P.append(f'<div class="row"><div class="w">{e(w)} {tags(t)}</div><div class="ex">{md(ex)}</div><div class="tr">{e(tr)}</div></div>')
    P.append("</div>")
P.append("</section>")

P.append('<section class="page"><div class="part-head"><span>Часть 2</span><h2 class="part">Поздравления, тосты, подарки</h2><p>Готовые формулы: праздничный разговор почти целиком из них и состоит.</p></div>')
for h, rows in N.PHRASES:
    P.append(f"<div class='cl'><h3>{e(h)}</h3><table>" + "".join(f"<tr><td class='es'>{e(a)}</td><td class='ru'>{e(b)}</td></tr>" for a, b in rows) + "</table></div>")
P.append("<h3>Устойчивые выражения</h3><table class='id'>" + "".join(f"<tr><td class='es'>{e(a)}</td><td><div class='ru'>{e(b)}</div><div class='ex'>{md(c)}</div></td></tr>" for a, b, c in N.IDIOMS) + "</table></section>")

P.append('<section class="page"><div class="part-head"><span>Часть 3</span><h2 class="part">Словечки и фразочки</h2><p>Слова, которыми приятно щегольнуть, и фразы, которые нужны каждый день.</p></div>')
P.append("<div class='blk'><div class='blk-h'><b>Вкусные слова</b><span>чтобы звучать на C1</span></div>" + "".join(f"<div class='row'><div class='w'>{e(w)} {tags(t)} <span class='tr'>— {e(ru)}</span></div><div class='ex'>{md(ex)}</div></div>" for w, t, ru, ex in N.WORDS) + "</div>")
P.append("<div class='blk'><div class='blk-h'><b>Фразы на каждый день</b><span>в праздничном контексте</span></div>" + "".join(f"<div class='row'><div class='w'>{e(w)} <span class='tr'>— {e(ru)}</span></div><div class='ex'>{md(ex)}</div></div>" for w, ru, ex in N.DAILY) + "</div></section>")

G = N.GRAMMAR
P.append(f'<section class="page"><div class="part-head"><span>Часть 4</span><h2 class="part">{e(G["title"])}</h2><p>Каждое поздравление — готовое упражнение на subjuntivo.</p></div>')
for t, d, exs in G["rules"]:
    P.append(f"<div class='gr'><h3>{e(t)}</h3><p>{e(d)}</p><ul>" + "".join(f"<li>{md(x)}</li>" for x in exs) + "</ul></div>")
P.append("<h3>Упражнение: превратите в пожелание</h3><p class='note'>Ответы набраны светлым: сначала скажите вслух, потом проверьте.</p><ol class='drill'>" + "".join(f"<li>{e(a)} → <span class='ans'>{e(b)}</span></li>" for a, b in G["drill"]) + "</ol></section>")

for i, t in enumerate(N.TEXTS, 1):
    badge = '<span class="tag ar">вариант: Аргентина</span>' if t["variant"] == "AR" else '<span class="tag st">нейтральный вариант</span>'
    P.append(f'<section class="page"><div class="t-head"><span class="num">Образец {i}</span><h2>{e(t["title"])}</h2><p>{badge}</p></div><div class="text">' + "".join(f"<p>{md(p)}</p>" for p in t["text"].split("\n\n")) + f"</div><p class='note'>{e(t['note'])}</p>")
    if i == len(N.TEXTS):
        P.append("<h3>Ваши монологи</h3><ol class='q'>" + "".join(f"<li>{e(q)}</li>" for q in N.QUESTIONS) + "</ol><p class='task'><b>Задание.</b> Расскажите аргентинскому другу, как вы встречаете Новый год, за 2 минуты. Используйте минимум 5 слов из «Русской зимы» и «Наших традиций», одно пожелание с subjuntivo и одну конструкцию «es como si + subj.».</p>")
    P.append("</section>")

P.append('<section class="page"><div class="part-head"><span>Проверка</span><h2 class="part">На проверку</h2><p>Лексику аргентинского варианта я сверял по «Словарю американизмов» Ассоциации академий испанского языка (ASALE). Вот что осталось под вопросом или было исправлено после сверки.</p></div><table class="id">'
 + "".join(f"<tr><td class='es'>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in N.CHECK) + "</table></section>")

CSS = open(os.path.join(D, "fonts", "local.css")).read()
STYLE = """
@page{size:A5;margin:16mm 14mm}
:root{--ink:#1d2219;--soft:#5d6655;--acc:#3e5230;--acc2:#a7b64a;--moon:#6f9a8a;--line:#dde3cf;--tint:#eef1e4;--act:#3e5230}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.6pt/1.45 Literata,serif;color:var(--ink)}
h1,h2,h3,.tag,.blk-h,.part-head span,.num,.cv-top,.w{font-family:Manrope,sans-serif}
b{font-weight:600}.page{break-before:page}
.cover{height:210mm;width:148mm;background:var(--acc);color:#fff;padding:22mm 16mm;display:flex;flex-direction:column;position:relative;overflow:hidden}
.cover::after{content:"";position:absolute;right:-40mm;bottom:-40mm;width:120mm;height:120mm;border-radius:50%;background:var(--acc2)}
.cover::before{content:"";position:absolute;right:20mm;bottom:40mm;width:38mm;height:38mm;border-radius:50%;background:var(--moon);z-index:1}
.cv-top{letter-spacing:.2em;text-transform:uppercase;font-weight:700;font-size:9pt;opacity:.85}
.cover h1{font-size:34pt;line-height:1.02;margin:14mm 0 6mm;font-weight:800}
.cv-sub{font-size:12pt;line-height:1.35;max-width:100mm;margin:0}
.cv-flags{margin-top:8mm;display:flex;gap:3mm}.cv-flags span{font:700 9pt Manrope;border:1.5px solid #fff;border-radius:99px;padding:1.2mm 4mm}
.cv-foot{margin-top:auto;font-size:9.5pt;opacity:.9;position:relative;z-index:2}
h2.part{font-size:18pt;line-height:1.1;margin:0 0 3mm;font-weight:800;color:var(--acc)}
h3{break-after:avoid;font-size:10.5pt;margin:5mm 0 2mm;font-weight:800}
.part-head{border-bottom:2px solid var(--acc);padding-bottom:3mm;margin-bottom:4mm}
.part-head span{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;color:var(--soft);font-weight:700}.part-head p{margin:0;color:var(--soft)}
.legend{background:var(--tint);border-radius:3mm;padding:2mm 4mm;margin:3mm 0}
.tag{display:inline-block;font-size:6.6pt;font-weight:700;padding:.25mm 1.6mm;border-radius:99px;margin-right:.8mm;vertical-align:1px;white-space:nowrap}
.tag.lv{background:var(--ink);color:#fff}.tag.st{background:var(--line);color:var(--ink)}.tag.es{background:#f6d7cf;color:#8f2d18}.tag.ar{background:#d5e6f5;color:#1d5486}
ol,ul{padding-left:5mm;margin:1mm 0}li{margin:1mm 0}
.blk{margin:0 0 4mm;border:1px solid var(--line);border-radius:3mm;overflow:hidden}
.blk-h{break-after:avoid;background:var(--tint);padding:1.8mm 3.5mm;display:flex;justify-content:space-between;align-items:baseline;gap:3mm}
.blk-h b{font-weight:800;font-size:11pt;color:var(--acc)}.blk-h span{color:var(--soft);font-size:8.5pt}
.row{padding:1.6mm 3.5mm;border-top:1px solid var(--line);break-inside:avoid}
.row .w{font-weight:700;font-size:9.2pt}.row .ex{font-style:italic}.row .ex b{color:var(--acc);font-style:italic}.tr{color:var(--soft);font-size:8.4pt;font-weight:400}
table{width:100%;border-collapse:collapse}td{vertical-align:top;padding:1.3mm 1.5mm;border-bottom:1px solid var(--line)}tr{break-inside:avoid}
td.es{font-weight:600;width:50%}td.ru{color:var(--soft)}table.id td.es{width:38%}table.id .ex{font-style:italic;font-size:8.8pt}table.id .ex b{color:var(--acc)}
.cl{break-inside:avoid;margin-bottom:2mm}
.gr{break-inside:avoid;border-left:3px solid var(--acc);padding-left:3mm;margin-bottom:3mm}.gr p{margin:0 0 1mm}.gr li b{color:var(--acc)}
.drill li{margin:1.5mm 0}.ans{color:#9aa58e;font-style:italic}
.t-head{background:var(--acc);color:#fff;margin:0 0 3mm;padding:4mm 5mm;border-radius:3mm}.t-head h2{margin:1mm 0;font-size:17pt;font-weight:800}.t-head p{margin:0}
.t-head .num{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;opacity:.85;font-weight:700}.t-head .tag{background:#fff;color:var(--acc)}
.text{background:var(--tint);border-left:3px solid var(--acc2);padding:2mm 4mm;border-radius:0 3mm 3mm 0}
.text p{margin:2mm 0;text-align:justify;hyphens:auto;orphans:3;widows:3}.text b{color:var(--acc)}
.drill{break-inside:avoid}.drill li{margin:.6mm 0}.note{font-size:8.6pt;color:var(--soft);margin:2mm 0}.q{break-inside:avoid}.q li{font-style:italic}
.task{break-inside:avoid;background:#eef3d6;border-radius:3mm;padding:2mm 4mm}
"""
open(os.path.join(D, "navidad.html"), "w").write(f"<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><title>{e(N.TITLE)}</title><style>{CSS}{STYLE}</style></head><body>{''.join(P)}</body></html>")
json.dump({k: getattr(N, k) for k in ["VOCAB", "PHRASES", "IDIOMS", "WORDS", "DAILY", "GRAMMAR", "TEXTS", "QUESTIONS"]}, open(os.path.join(D, "navidad.json"), "w"), ensure_ascii=False, indent=1)
print("ok")
