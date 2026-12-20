# Español B2–C1

Тренажёр разговорного испанского (Испания и Аргентина) и книги для чтения.

**Тренажёр:** https://pro100dobriu4elovek-dotcom.github.io/espanol-b2c1/

## Главы

| Глава | PDF |
|---|---|
| 🎄 Navidad y Año Nuevo — праздничный выпуск | [book/Navidad_y_Ano_Nuevo.pdf](book/Navidad_y_Ano_Nuevo.pdf) |
| 1 · Cuerpo y salud — тело и здоровье | [book/Libro1_Cuerpo_y_salud.pdf](book/Libro1_Cuerpo_y_salud.pdf) |
| 2 · Mente y emociones — психика | [book/Libro2_Mente_y_emociones.pdf](book/Libro2_Mente_y_emociones.pdf) |
| 3 · Sociedad y dinero — общество и деньги | [book/Libro3_Sociedad_y_dinero.pdf](book/Libro3_Sociedad_y_dinero.pdf) |
| 4 · La vida diaria — быт до мелочей | [book/Libro4_La_vida_diaria.pdf](book/Libro4_La_vida_diaria.pdf) |

В тренажёре у каждой главы свои темы для монолога, тексты, колоды карточек и справочник.
Прогресс (выученные карточки, история монологов) хранится в браузере отдельно по каждой главе.
Синонимы, клише и фразеологизмы — общий раздел для всех глав.

## Приложение для Android

Последняя версия: [Espanol-B2-C1.apk](https://github.com/pro100dobriu4elovek-dotcom/espanol-b2c1/releases/latest/download/Espanol-B2-C1.apk) (страница [релизов](https://github.com/pro100dobriu4elovek-dotcom/espanol-b2c1/releases)).

- Работает без интернета; распознавание речи — системное (Google), офлайн при скачанном испанском языковом пакете.
- Новые темы и правки приходят с сайта сами (`data.json`), переустанавливать не нужно.
- О новой версии самого приложения появляется сообщение с кнопкой «Скачать».
- Сборка: `app/` (Capacitor), `.github/workflows/android.yml`; новая версия в `app/version.txt` → релиз `app-vX.Y.Z` с APK.

## Как устроено

- `src/tomoN.py`, `src/navidad.py` — содержание книг: каждое слово в полной фразе.
- `src/build_book.py` — вёрстка книги (HTML → PDF через Playwright) и JSON для тренажёра.
- `src/tools/check.py` — проверка всех испанских слов орфографическими словарями es_ES и es_AR (hunspell) и частотным словарём.
- Аргентинская лексика сверена по «Diccionario de americanismos» (ASALE); спорное — в разделе «На проверку» в конце каждой книги.
- `src/trainer/src.html` + `src/trainer/build.py` → `index.html`.
