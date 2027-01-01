Рилс «Тоқтатпасаң», 1080x1440, 49 c.

- `scenes.py` монтажный лист: тайминги, слова, сцены; `kit.py` инструменты; `render.py` сборка.
- `WORK` указывает на папку с исходниками: `f/1..4` кадры дублей, `m/` маски (`matte.py`, затем `prep_masks.py`), `ref/tt.mp4` трек. Сами исходники в репозиторий не входят.
- Предпросмотр: `python3 render.py sheet out.jpg 1.5 25.3`; видео: `python3 render.py video out.mp4`.
- Шрифты Inter Tight, Caveat, Oswald, Lobster: SIL Open Font License 1.1, https://openfontlicense.org
