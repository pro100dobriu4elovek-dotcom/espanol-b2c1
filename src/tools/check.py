"""Проверка книги: все испанские слова — через hunspell (es_ES + es_AR),
редкие заголовки — через частотный словарь wordfreq."""
import sys, re, importlib, subprocess, json
from wordfreq import zipf_frequency
sys.path.insert(0, '/home/user/espanol')
m = importlib.import_module(sys.argv[1])
CYR = re.compile('[а-яё]', re.I)
es_strings, heads = [], []
def add(s, head=False):
    if not s: return
    s = re.sub(r'\*\*', '', s)
    parts = re.split(r'\(([^)]*)\)', s)  # убираем русские пояснения в скобках
    s = ' '.join(p for p in parts if not CYR.search(p))
    if CYR.search(s):
        s = ' '.join(w for w in s.split() if not CYR.search(w))
    es_strings.append(s)
    if head: heads.append(s)
if hasattr(m, 'TOPICS'):
    for t in m.TOPICS:
        add(t['title'])
        for bes, bru, items in t['vocab']:
            add(bes)
            for w, tag, sen, tr in items: add(w, True); add(sen)
        for es, ru in t['expressions']: add(es, True)
        add(t['text']['title']); add(t['text']['text'])
        for q in t['questions']: add(q)
for es, ru, ex in getattr(m, 'IDIOMS', []): add(es, True); add(ex)
for w, lv, ru, ex in getattr(m, 'WORDS', []): add(w, True); add(ex)
for w, ru, ex in getattr(m, 'DAILY', []): add(w, True); add(ex)
g = getattr(m, 'GRAMMAR', None)
if g:
    for t, d, exs in g['rules']:
        for e in exs: add(e)
    for a, b in g['drill']: add(b)
text = '\n'.join(es_strings)
toks = sorted(set(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", text)))
r = subprocess.run(['hunspell', '-d', 'es_ES,es_AR', '-l'], input='\n'.join(toks), capture_output=True, text=True)
unknown = sorted(set(r.stdout.split()))
print('Токенов:', len(toks), '| неизвестных hunspell:', len(unknown))
print('  ', ' '.join(unknown))
rare = []
for h in heads:
    for w in re.findall(r"[a-záéíóúüñ]{4,}", h.lower()):
        f = zipf_frequency(w, 'es')
        if f < 2.0: rare.append((round(f, 2), w))
print('Редкие слова в заголовках (zipf<2):', ' '.join(f'{w}:{f}' for f, w in sorted(set(rare))))
