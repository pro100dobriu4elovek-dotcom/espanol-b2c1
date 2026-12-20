"""Сборка тренажёра: src.html + данные глав → index.html.
Главы: праздничный выпуск (navidad.json) и книги (cuerpo.json, mente.json, sociedad.json, casa.json).
Общий раздел (синонимы, клише, идиомы, грамматика C1) — из data.json старого тома."""
import json, os, re, unicodedata
d = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(d, '..')
J = lambda n: json.load(open(os.path.join(root, n)))
old = J('data.json')
COMMON = {k: old[k] for k in ['SYNONYMS', 'CLICHES', 'IDIOMS_COMMON', 'IDIOMS_ES', 'IDIOMS_AR', 'IDIOMS_AR_STRONG', 'GRAMMAR']}
plain = lambda s: re.sub(r'\*\*', '', s)
ascii_ = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()

chapters = []
if os.path.exists(os.path.join(root, 'navidad.json')):
    n = J('navidad.json')
    exprs = [[es, ru] for es, ru, _ in n['IDIOMS']] + [[es, ru] for es, ru, _ in n['DAILY']]
    exprs += [[w, plain(tr)] for blk in n['VOCAB'] for w, tag, s, tr in blk[2] if w in ('pedir un deseo', 'brindar / el brindis', 'las doce campanadas')]
    chapters.append({
        'id': 'nav', 'short': '🎄 Праздники', 'title': 'Navidad y Año Nuevo', 'ru': 'Праздничный выпуск',
        'pdf': 'book/Navidad_y_Ano_Nuevo.pdf',
        'topics': [{'title': t['title'], 'ru': 'Праздники: Аргентина' if t['variant'] == 'AR' else 'Праздники: Россия',
                    'variant': t['variant'], 'ttitle': t['title'], 'expressions': exprs, 'text': t['text'], 'note': t['note'],
                    'questions': n['QUESTIONS']} for t in n['TEXTS']],
        'decks': [
            {'id': 'nvoc', 'name': 'Праздники: лексика', 'cards': [{'es': w, 'ru': tr, 'ex': s} for blk in n['VOCAB'] for w, tag, s, tr in blk[2]]},
            {'id': 'nfr', 'name': 'Поздравления и идиомы', 'cards': [{'es': es, 'ru': r, 'ex': ''} for g in n['PHRASES'] for es, r in g[1]] + [{'es': es, 'ru': r, 'ex': x} for es, r, x in n['IDIOMS']]},
            {'id': 'nsl', 'name': '✨ Словечки и фразочки', 'cards': [{'es': w, 'ru': r, 'ex': x} for w, lv, r, x in n['WORDS']] + [{'es': w, 'ru': r, 'ex': x} for w, r, x in n['DAILY']]},
        ],
        'vocab': [{'topic': 'Лексика', 'blocks': n['VOCAB']},
                  {'topic': 'Поздравления, тосты, подарки', 'blocks': [[h, '', [[es, '', '', ru] for es, ru in rows]] for h, rows in n['PHRASES']]}],
        'idioms_t': 'Устойчивые выражения', 'idioms': n['IDIOMS'], 'words': n['WORDS'], 'daily': n['DAILY'], 'grammar': n['GRAMMAR'],
    })

for slug, short in [('cuerpo', '1 · Тело'), ('mente', '2 · Психика'), ('sociedad', '3 · Общество'), ('casa', '4 · Быт')]:
    p = os.path.join(root, slug + '.json')
    if not os.path.exists(p): continue
    b = json.load(open(p))
    decks = [{'id': f'{slug}-v{i}', 'name': f'Тема {i}. {t["ru"]}: лексика',
              'cards': [{'es': w, 'ru': tr, 'ex': s} for blk in t['vocab'] for w, tag, s, tr in blk[2]]}
             for i, t in enumerate(b['TOPICS'], 1)]
    decks.append({'id': f'{slug}-x', 'name': 'Выражения для монолога', 'cards': [{'es': es, 'ru': ru, 'ex': ''} for t in b['TOPICS'] for es, ru in t['expressions']]})
    decks.append({'id': f'{slug}-i', 'name': b['IDIOMS_T'], 'cards': [{'es': es, 'ru': ru, 'ex': x} for es, ru, x in b['IDIOMS']]})
    decks.append({'id': f'{slug}-s', 'name': '✨ Словечки и фразочки', 'cards': [{'es': w, 'ru': r, 'ex': x} for w, lv, r, x in b['WORDS']] + [{'es': w, 'ru': r, 'ex': x} for w, r, x in b['DAILY']]})
    chapters.append({
        'id': slug, 'short': short, 'title': b['TITLE'], 'ru': b['RU'],
        'pdf': f"book/Libro{b['NUM']}_{ascii_(b['TITLE']).replace(' ', '_')}.pdf",
        'topics': [{'title': t['title'], 'ru': t['ru'], 'variant': t['text']['variant'], 'ttitle': t['text']['title'], 'expressions': t['expressions'],
                    'text': t['text']['text'], 'note': t['text']['note'], 'questions': t['questions']} for t in b['TOPICS']],
        'decks': decks,
        'vocab': [{'topic': f'{t["title"]} — {t["ru"]}', 'blocks': t['vocab']} for t in b['TOPICS']],
        'idioms_t': b['IDIOMS_T'], 'idioms': b['IDIOMS'], 'words': b['WORDS'], 'daily': b['DAILY'], 'grammar': b['GRAMMAR'],
    })

data = {'COMMON': COMMON, 'CHAPTERS': chapters}
# версия материалов: меняется только когда меняется содержимое (по ней приложение подтягивает обновления)
import hashlib, time
h = hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
vf = os.path.join(d, 'data_version.json')
prev = json.load(open(vf)) if os.path.exists(vf) else {}
v = prev['v'] if prev.get('hash') == h else int(time.strftime('%Y%m%d%H%M%S'))
json.dump({'hash': h, 'v': v}, open(vf, 'w'))
data = {'schema': 1, 'v': v, **data}
open(os.path.join(d, 'data.json'), 'w').write(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
js = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
s = open(os.path.join(d, 'src.html')).read().replace('/*DATA*/', js)
open(os.path.join(d, 'index.html'), 'w').write(s)
print(len(s), 'bytes;', 'chapters:', ', '.join(c['id'] for c in chapters))
