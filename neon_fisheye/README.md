# Neon fisheye reel
9:16 lyric reel: matted performer in a fisheye circle, ice-blue glow, kinetic yellow/white type.

`WORKDIR` needs `models/rvm.onnx` (Robust Video Matting, MobileNetV3), `src/a.mp4`, `src/b.mp4`, `ref/song.mp4`.

    cd WORKDIR && python3 matte.py a && python3 matte.py b
    mkdir fr; for c in a b; do
      ffmpeg -i src/$c.mp4 -vf fps=30000/1001 -q:v 2 fr/${c}_%04d.jpg
      ffmpeg -i src/${c}_pha.mkv fr/${c}p_%04d.png; done
    python3 render.py WORKDIR out.mp4            # or --still 1.5,2.1 sheet.jpg

Cuts: `SH`, lyrics: `LY`, lip-sync offsets: `LAG` in render.py. Needs numpy, opencv, pillow, onnxruntime, ffmpeg.
Fonts (Inter, Shantell Sans) are SIL OFL, from Google Fonts.

## 4:3 vinyl cut (`reel43.py`)
Spinning record, smaller undistorted performer, stock cutaways and sound design. After the matting steps above:

    python3 broll.py WORKDIR     # Mixkit clips + effects (free licence), not committed
    python3 sfx.py WORKDIR       # song + effects -> mix.wav
    python3 reel43.py WORKDIR out.mp4

Clips `c` and `d` (black-and-white look) go through the same matting steps as `a` and `b`.

Lettering faces are not committed. Put them in `WORKDIR/type/`: `nauryz.ttf` (NauryzRedKeds), `mars.otf` (TD Mars),
`chris.ttf` (Christopher Cyrillic), `marker.ttf` (Shantell Sans ExtraBold Italic, roughened into a brush in code).
