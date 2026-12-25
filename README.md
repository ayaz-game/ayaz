![АЯЗ](game/app/og.jpg)

# АЯЗ

Браузерный 3D-хоррор от первого лица. Астана, третий год ядерной зимы. Связь пропала, город замёрз, а твоя сестра ждёт на Алтае.

**Играть: https://ayaz-game.vercel.app**

Бесплатно, без установки, на компьютере и телефоне. На русском и қазақша. Все события и люди выдуманы.

## Что в игре

- Открытый город по карте OpenStreetMap: больше 7 тысяч зданий, линия LRT, парки и аэропорт
- 23 сюжетные миссии, 4 побочные, мультик в начале
- Поезд, велосипеды, снегоход, мотоцикл и самолёт
- Режимы «Пережить ночь», «Гулять по городу» и «Полёт над городом»
- 14 огней и 16 спрятанных рисунков
- Три уровня сложности

## Как запустить у себя

Просто поиграть, сборка не нужна:

```
cd game
python3 -m http.server 8000
```

Менять код:

```
npm install
npm run build
npm start
```

Откройте http://localhost:8000

## Что где лежит

- `src/` исходный код: рендер, физика, существа, сюжет и тексты
- `game/` готовая игра, эта папка публикуется на сайт
- `build.mjs` сборка `src/` в `game/`
- `tools/gen/` генератор города, музыки и вывесок на Python и Blender. Пути внутри привязаны к рабочей машине автора, перед запуском замените `/home/claude/ayaz3` на свою папку
- `tools/film/` как снят мультик
- `tools/test/` автоматические проверки

## Хочешь улучшить?

Присылай pull request, идеи и баги. С чего начать, написано в [CONTRIBUTING.md](CONTRIBUTING.md).

## Лицензия

Код под лицензией [MIT](LICENSE). Голоса, мультик, плакаты с фотографиями и логотип ARKAR под неё не попадают, подробно в [ASSETS.md](ASSETS.md).

Код написан вместе с Claude.

---

## In English

AYAZ is a free first-person 3D horror game that runs in the browser. It is set in a frozen, fictional Astana, three years into a nuclear winter. Play it at https://ayaz-game.vercel.app (Russian and Kazakh).

The code is MIT licensed, pull requests are welcome. Voices, the film and posters with photos are not licensed for reuse, see [ASSETS.md](ASSETS.md).

## Қазақша

«АЯЗ», браузерде ашылатын тегін 3D хоррор ойын. Оқиға мұз құрсанған ойдан шығарылған Астанада өтеді. Код ашық, жақсартуларыңызды күтеміз.
