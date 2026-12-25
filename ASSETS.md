# Что можно брать, а что нет

Лицензия MIT (файл `LICENSE`) действует **только на код**: `src/`, `tools/`, `build.mjs` и собранный из них `game/js/ayaz.js`.

| Материал | Где лежит | Условия |
|---|---|---|
| Музыка | `game/snd/m_*.mp3` | сделана кодом `tools/gen/music.py`, можно брать с указанием игры |
| Карта города | `game/w/`, `tools/city/` | данные © участники OpenStreetMap, лицензия ODbL |
| Текстуры и часть моделей | `game/t/`, `game/tm/` | Poly Haven, ambientCG, OpenGameArt, Kayque Rotondo (CC0) |
| Основа лиц | `tools/gen/heads.json` | MakeHuman (CC0) |
| Живые люди, твари, замёрзшие, руки героя | `game/w/r/`, `tools/gen/rp/` | сделаны на основе MakeHuman (тело, одежда, кожа, волосы, CC0) |
| Волк, тварь, гигантская ворона | `game/w/r/`, `tools/gen/rp/beasts*.py` | вылеплены кодом для этой игры |
| Револьвер, ружьё, винтовка, фонарь | `game/w/r/guns*`, `tools/gen/rp/guns.py` | сделаны кодом для этой игры, без марок и клейм |
| Огни городов в мультике | `tools/film/` | GeoNames (CC BY 4.0), берега: Natural Earth |
| Шрифты | `tools/fonts/` | Fira Sans, Caveat (SIL Open Font License) |
| Движок | внутри `game/js/ayaz.js` | three.js (MIT) |
| **Голоса** | `game/snd/ru_*`, `game/snd/kk_*`, звук мультика | **нельзя** использовать отдельно от игры |
| **Мультик** | `game/film/` | **нельзя** использовать отдельно от игры |
| **Плакаты с фотографиями людей** | `game/tm/ban*.webp` | **все права защищены**. В своей версии игры замените их |
| **ARKAR**, название и логотип | вывески в игре | **все права защищены** |

---

**In short:** the MIT license covers the code only. Voices, the animated film, posters with photos of real people and the ARKAR name and logo are not licensed for reuse. If you publish a fork, replace them.
