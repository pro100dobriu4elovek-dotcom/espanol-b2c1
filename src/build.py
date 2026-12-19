import html, re, json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import content as C

def md(s):
    s = html.escape(s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

def tag(t):
    t = t.strip()
    cls = "lv" if t in ("B2", "C1") else ("ar" if "AR" in t else ("es" if t.startswith("ES") else "st"))
    return f'<span class="tag {cls}">{html.escape(t)}</span>'

def tags(level, note):
    out = tag(level)
    for part in [p.strip() for p in note.split(",")]:
        if part: out += tag(part)
    return out

P = []
# Cover
P.append(f"""<section class="cover">
<div class="cv-top">{C.VOLUME}</div>
<h1>{C.TITLE}</h1>
<p class="cv-sub">{C.SUBTITLE}</p>
<div class="cv-flags"><span>España</span><span>Argentina</span></div>
<p class="cv-foot">Для тех, кто уже говорит и хочет говорить богаче, точнее и увереннее</p>
</section>""")

# How to use
P.append('<section class="page"><h2 class="part">Как работать с книгой</h2>')
P.append("<p class='lead'>Эта книга не учит язык с нуля. Она помогает тем, кто уже объясняется по-испански, перейти от «меня понимают» к «я говорю красиво»: разнообразно, связно и с живыми выражениями.</p>")
P.append("<div class='legend'><p><b>Пометки:</b></p><p>" + tag("B2") + " " + tag("C1") + " уровень · " + tag("разг.") + " " + tag("нейтр.") + " " + tag("книжн.") + " стиль · " + tag("ES") + " Испания · " + tag("AR") + " Аргентина</p></div>")
P.append("<h3>Цикл одной темы (30–40 минут)</h3><ol class='steps'>")
for t, d in C.METHOD:
    P.append(f"<li><b>{html.escape(t)}.</b> {html.escape(d)}</li>")
P.append("</ol><h3>Чек-лист самопроверки монолога</h3><ul class='check'>")
for c in C.CHECKLIST:
    P.append(f"<li>{html.escape(c)}</li>")
P.append("</ul>")
P.append("<h3>Содержание</h3><ol class='toc'><li>Синонимы к базовым словам</li><li>Клише для монолога</li><li>Темы с образцами</li><li>Фразеологизмы: общие, Испания, Аргентина</li><li>Грамматика C1 в живой речи</li></ol></section>")

# Part 1
P.append('<section class="page"><div class="part-head"><span>Часть 1</span><h2 class="part">Синонимы к базовым словам</h2><p>Слова, которые мы повторяем по десять раз за минуту, и чем их заменить.</p></div>')
for base, ru, items in C.SYNONYMS:
    P.append(f'<div class="syn"><div class="syn-h"><span class="w">{html.escape(base)}</span><span class="r">{html.escape(ru)}</span></div>')
    for v, lv, note, ex, tr in items:
        P.append(f'<div class="row"><div class="v">{html.escape(v)} <span class="tg">{tags(lv, note)}</span></div><div class="ex">{md(ex)}</div><div class="tr">{html.escape(tr)}</div></div>')
    P.append("</div>")
P.append("</section>")

# Part 2
P.append('<section class="page"><div class="part-head"><span>Часть 2</span><h2 class="part">Клише для монолога</h2><p>Готовые «рамки», которые держат речь, пока вы думаете о содержании.</p></div>')
for fn, items in C.CLICHES:
    P.append(f'<div class="cl"><h3>{html.escape(fn)}</h3><table>')
    for es, ru in items:
        P.append(f"<tr><td class='es'>{html.escape(es)}</td><td class='ru'>{html.escape(ru)}</td></tr>")
    P.append("</table></div>")
P.append("</section>")

# Part 3
P.append('<section class="page part-only"><div class="part-head big"><span>Часть 3</span><h2 class="part">Темы с образцами</h2><p>В каждой теме: ключевые выражения, лексика, образец монолога уровня C1 и вопросы для своих монологов. Жирным выделены конструкции, которые стоит украсть.</p></div></section>')
for i, t in enumerate(C.TOPICS, 1):
    badge = '<span class="tag ar">вариант: Аргентина</span>' if t["variant"] == "AR" else '<span class="tag st">нейтральный вариант</span>'
    P.append(f'<section class="page topic"><div class="t-head"><span class="num">Тема {i}</span><h2>{html.escape(t["title"])}</h2><p>{html.escape(t["ru"])} {badge}</p></div>')
    P.append("<h3>Ключевые выражения</h3><table class='kv'>")
    for es, ru in t["expressions"]:
        P.append(f"<tr><td class='es'>{html.escape(es)}</td><td class='ru'>{html.escape(ru)}</td></tr>")
    P.append("</table><h3>Лексика</h3><div class='vocab'>")
    for es, ru in t["vocab"]:
        P.append(f"<div><b>{html.escape(es)}</b> — {html.escape(ru)}</div>")
    P.append("</div>")
    P.append("<h3>Образец монолога</h3><div class='text'>")
    for para in t["text"].split("\n\n"):
        P.append(f"<p>{md(para)}</p>")
    P.append(f"</div><p class='note'>{html.escape(t['note'])}</p>")
    P.append("<h3>Ваши монологи</h3><ol class='q'>")
    for q in t["questions"]:
        P.append(f"<li>{html.escape(q)}</li>")
    P.append("</ol><p class='task'><b>Задание.</b> Перескажите образец за 2 минуты, не глядя в текст. Затем ответьте на любые два вопроса, используя минимум 5 выражений из этой темы и 3 связки из Части 2.</p></section>")

# Part 4
def idioms(title, sub, rows, cls=""):
    out = [f'<div class="id-block {cls}"><h3>{title}</h3><p class="sub">{sub}</p><table class="id">']
    for es, ru, ex in rows:
        out.append(f"<tr><td class='es'>{html.escape(es)}</td><td><div class='ru'>{html.escape(ru)}</div><div class='ex'>{html.escape(ex)}</div></td></tr>")
    out.append("</table></div>")
    return "".join(out)
P.append('<section class="page"><div class="part-head"><span>Часть 4</span><h2 class="part">Фразеологизмы</h2><p>Общие выражения можно смело употреблять везде. Испанские и аргентинские лучше не смешивать: в Буэнос-Айресе «me mola» прозвучит забавно, а в Мадриде «estoy al horno» могут не понять.</p></div>')
P.append(idioms("Общие", "Понятны и в Испании, и в Латинской Америке", C.IDIOMS_COMMON))
P.append(idioms('Испания <span class="tag es">ES</span>', "Разговорная речь Испании", C.IDIOMS_ES))
P.append(idioms('Аргентина <span class="tag ar">AR</span>', "Разговорная речь Аргентины (риоплатский вариант)", C.IDIOMS_AR))
P.append(idioms("Грубовато: понимать, а употреблять осторожно", "Очень частотны в Аргентине, но только между своими", C.IDIOMS_AR_STRONG, "warn"))
P.append("</section>")

# Part 5
P.append('<section class="page"><div class="part-head"><span>Часть 5</span><h2 class="part">Грамматика C1 в живой речи</h2><p>Только то, что действительно звучит в монологах и отличает уровень C1 от B1.</p></div>')
for t, d, exs in C.GRAMMAR:
    P.append(f"<div class='gr'><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p><ul>")
    for e in exs:
        P.append(f"<li>{md(e)}</li>")
    P.append("</ul></div>")
P.append("<div class='next'><h3>В следующих томах</h3><p>" + " · ".join(html.escape(x) for x in C.NEXT_TOPICS) + "</p></div></section>")

CSS = open(os.path.join(os.path.dirname(__file__), "fonts", "local.css")).read()
STYLE = """
@page{size:A5;margin:16mm 14mm 16mm 14mm}

:root{--ink:#22201c;--soft:#6b645a;--acc:#b8432b;--acc2:#e9b44c;--ar:#2b74b8;--paper:#fffdf8;--line:#e8dfcf;--tint:#f7efe1}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.6pt/1.45 Literata,serif;color:var(--ink)}
h1,h2,h3,.tag,.syn-h,.part-head span,.num,.cv-top{font-family:Manrope,sans-serif}
b{font-weight:600}
.page{break-before:page}
.cover{height:210mm;width:148mm;background:var(--acc);color:#fff;padding:22mm 16mm;display:flex;flex-direction:column;position:relative;overflow:hidden}
.cover::after{content:"";position:absolute;right:-40mm;bottom:-40mm;width:120mm;height:120mm;border-radius:50%;background:var(--acc2);opacity:.9}
.cover::before{content:"";position:absolute;right:20mm;bottom:38mm;width:40mm;height:40mm;border-radius:50%;background:#7cb8e8;z-index:1}
.cv-top{letter-spacing:.2em;text-transform:uppercase;font-weight:700;font-size:9pt;opacity:.85}
.cover h1{font-size:40pt;line-height:1;margin:14mm 0 6mm;font-weight:800}
.cv-sub{font-size:13pt;line-height:1.35;max-width:95mm;margin:0}
.cv-flags{margin-top:8mm;display:flex;gap:3mm}.cv-flags span{font:700 9pt Manrope;border:1.5px solid #fff;border-radius:99px;padding:1.2mm 4mm}
.cv-foot{margin-top:auto;max-width:70mm;font-size:9.5pt;opacity:.9;position:relative;z-index:2}
h2.part{font-size:19pt;line-height:1.1;margin:0 0 3mm;font-weight:800;color:var(--acc)}
h3{break-after:avoid;font-size:10.5pt;margin:5mm 0 2mm;font-weight:800;color:var(--ink)}
.part-head{border-bottom:2px solid var(--acc);padding-bottom:3mm;margin-bottom:4mm}
.part-head span{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;color:var(--soft);font-weight:700}
.part-head p{margin:0;color:var(--soft)}
.part-only{display:flex;align-items:center;min-height:170mm}.part-head.big h2{font-size:28pt}.part-head.big{border:0}
.lead{font-size:11pt}
.legend{background:var(--tint);border-radius:3mm;padding:2mm 4mm;margin:3mm 0}.legend p{margin:1mm 0}
.tag{display:inline-block;font-size:6.6pt;font-weight:700;padding:.25mm 1.6mm;border-radius:99px;margin-right:.8mm;vertical-align:1px;white-space:nowrap}
.tag.lv{background:var(--ink);color:#fff}.tag.st{background:var(--line);color:var(--ink)}
.tag.es{background:#f6d7cf;color:#8f2d18}.tag.ar{background:#d5e6f5;color:#1d5486}
ol,ul{padding-left:5mm;margin:1mm 0}li{margin:1mm 0}
ul.check{list-style:none;padding:0}ul.check li::before{content:"☐ ";color:var(--acc)}
.syn{margin:0 0 4mm;border:1px solid var(--line);border-radius:3mm;overflow:hidden}
.syn-h{break-after:avoid;background:var(--tint);padding:1.8mm 3.5mm;display:flex;justify-content:space-between;align-items:baseline}
.syn-h .w{font-weight:800;font-size:11.5pt;color:var(--acc)}.syn-h .r{color:var(--soft);font-size:8.5pt}
.row{padding:1.6mm 3.5mm;border-top:1px solid var(--line);break-inside:avoid}
.row .v{font-family:Manrope;font-weight:700;font-size:9.4pt}
.row .ex{font-style:italic}.row .ex b{font-style:italic;color:var(--acc)}
.row .tr{color:var(--soft);font-size:8.4pt}
table{width:100%;border-collapse:collapse}td{vertical-align:top;padding:1.3mm 1.5mm;border-bottom:1px solid var(--line)}
td.es{font-weight:600;width:52%}td.ru{color:var(--soft)}
.cl{break-inside:avoid;margin-bottom:2mm}
.t-head{background:var(--acc);color:#fff;margin:0 0 3mm;padding:4mm 5mm;border-radius:3mm}
.t-head h2{margin:1mm 0;font-size:17pt;font-weight:800}.t-head p{margin:0}.t-head .num{font-size:8pt;letter-spacing:.15em;text-transform:uppercase;opacity:.85;font-weight:700}
.t-head .tag{background:#fff;color:var(--acc)}
.vocab{columns:2;column-gap:5mm;font-size:9pt}.vocab div{break-inside:avoid;margin-bottom:1mm}
.text{background:var(--tint);border-left:3px solid var(--acc2);padding:2mm 4mm;border-radius:0 3mm 3mm 0}
.text{break-inside:auto}.text p{orphans:3;widows:3;margin:2mm 0;text-align:justify;hyphens:auto}.text b{color:var(--acc)}
.note{font-size:8.6pt;color:var(--soft);margin:2mm 0}
.task{break-inside:avoid;break-before:avoid;background:#fff4dc;border-radius:3mm;padding:2mm 4mm}
.q{break-inside:avoid}.q li{font-style:italic}
.id-block{margin-bottom:3mm}.id-block .sub{margin:-1mm 0 1mm;color:var(--soft);font-size:8.6pt}
table.id td.es{width:40%;color:var(--ink)}table.id .ex{font-style:italic;font-size:8.6pt}
table.id tr{break-inside:avoid}
.warn{background:#fbeee9;border-radius:3mm;padding:1mm 3mm}
.gr{break-inside:avoid;border-left:3px solid var(--acc);padding-left:3mm;margin-bottom:3mm}.gr p{margin:0 0 1mm}.gr li b{color:var(--acc)}
.next{margin-top:5mm;background:var(--tint);border-radius:3mm;padding:2mm 4mm}
"""
doc = f"<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><title>{C.TITLE} — {C.VOLUME}</title><style>{CSS}{STYLE}</style></head><body>{''.join(P)}</body></html>"
open(os.path.join(os.path.dirname(__file__), "book.html"), "w").write(doc)

# данные для будущего тренажёра
data = {k: getattr(C, k) for k in ["SYNONYMS", "CLICHES", "TOPICS", "IDIOMS_COMMON", "IDIOMS_ES", "IDIOMS_AR", "IDIOMS_AR_STRONG", "GRAMMAR"]}
json.dump(data, open(os.path.join(os.path.dirname(__file__), "data.json"), "w"), ensure_ascii=False, indent=1)
print("ok")
