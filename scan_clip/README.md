# scan_clip — монтаж в стиле «скан + маркеры», 4:3

Исходное видео, готовый ролик и модели в репозиторий не входят.

1. `ffmpeg -i материал.mp4 -vf "fps=24,crop=1052:592:114:0" -q:v 2 work/src/%05d.jpg` и звук в `work/full.wav`
2. `matte.py` — маски людей (MODNet, ONNX)
3. `objects.py` — предметы для карточек (Blender `bpy`, CC0-данные MakeHuman из MPFB, путь в `MPFB_DATA`)
4. `edit.py work out all` — кадры; `sfx.py` — звук; затем склейка в ffmpeg (24 к/с)

В `edit.py`: `SHOTS` — планы, `CUTS` — перебивки, `TXT` — все титры с таймингом.
Шрифты: Great Vibes, Bad Script, Montserrat Alternates (лицензия OFL, `fonts/`).

Полная версия (95 с): `NOTEXT=1 python3 full.py work outb all` — чистый слой, `captions.py work outb outt all` — динамика (`fx.py`) и титры, каждое слово на своём времени, `full.py work sound mix.wav` — звук с тихими эффектами.

Отдельная партия (21 с, 3:4, кинетическая типографика): `python3 juzz.py work out all` и `python3 juzz.py work sound mix.wav`. Вырезанные фото и шрифты лежат в рабочей папке (`dj/`), в репозиторий не входят.

Единый ролик 4:3: партия (такты 33–45) собирается в `fx.py` (`photo` — фото в общем стиле, `shot` — другой план клипа), фото с масками лежат в рабочей папке `dj/`. Зелёный вариант партии для 4:3: `WIDE=1 python3 juzz.py …`, звук сводит `join.py`.
