"""Готовит www/ для Android-приложения из index.html сайта.

Шрифты Manrope кладутся внутрь приложения (работает без интернета),
вместо подключения Google Fonts.
"""
import pathlib, re, shutil

APP = pathlib.Path(__file__).resolve().parent
ROOT = APP.parent
WWW = APP / 'www'
shutil.rmtree(WWW, ignore_errors=True)
(WWW / 'fonts').mkdir(parents=True)

css = []
for f in sorted((ROOT / 'src/fonts').glob('Manrope-*.woff2')):
    shutil.copy(f, WWW / 'fonts' / f.name)
for rule in re.findall(r"@font-face\{font-family:'Manrope'.*?\}", (ROOT / 'src/fonts/local.css').read_text()):
    css.append(rule.replace('url(fonts/', 'url('))
(WWW / 'fonts/manrope.css').write_text('\n'.join(css) + '\n')

html = (ROOT / 'index.html').read_text()
html, n = re.subn(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">',
                  '<link rel="stylesheet" href="fonts/manrope.css">', html)
assert n == 1, 'не найдено подключение Google Fonts'
(WWW / 'index.html').write_text(html)
print('www ok:', len(html), 'bytes,', len(css), 'font faces')
