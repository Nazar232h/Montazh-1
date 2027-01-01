# scan_clip — монтаж в стиле «скан + маркеры», 4:3

Исходное видео, готовый ролик и модели в репозиторий не входят.

1. `ffmpeg -i материал.mp4 -vf "fps=24,crop=1052:592:114:0" -q:v 2 work/src/%05d.jpg` и звук в `work/full.wav`
2. `matte.py` — маски людей (MODNet, ONNX)
3. `objects.py` — предметы для карточек (Blender `bpy`, CC0-данные MakeHuman из MPFB, путь в `MPFB_DATA`)
4. `edit.py work out all` — кадры; `sfx.py` — звук; затем склейка в ffmpeg (24 к/с)

В `edit.py`: `SHOTS` — планы, `CUTS` — перебивки, `TXT` — все титры с таймингом.
Шрифты: Great Vibes, Bad Script, Montserrat Alternates (лицензия OFL, `fonts/`).
