# Кинетические субтитры для липсинка
1. `python segment.py` — в папке с `src/lip.mp4` и `models/{seg,face}.tflite` (MediaPipe selfie_multiclass / blaze_face) делает `mask.npy`.
2. `python render.py lip.mp4 mask.npy out.mp4` — рендер 1080x1920. Слова, тайминги и стили лежат в списке `ITEMS`.

Исходное и готовое видео в репозиторий не добавлены. Шрифты: Dela Gothic One, Playfair Display, Caveat (SIL OFL 1.1, тексты лицензий в `fonts/`).
