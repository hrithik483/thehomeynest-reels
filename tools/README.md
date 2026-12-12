# THN tools

Run from the repo root. Python 3 with Pillow and numpy, and ffmpeg.

- `aipan_reel.py spec.json out.mp4`: Aipan Luxe reel. The spec holds a 1–2 line title, an optional subtitle, 3–8 shots (`clip` from `assets/clips/` with a `start` second, or `photo` from `assets/photos/` with a slow zoom), each with a short handwritten caption, and the end card text. Each shot is 1.9 s; intro 2.2 s; end card 2.8 s. The output is already encoded for the Instagram API and carries no location metadata. The docstring has an example.
- `aipan_photo.py spec.json out_prefix`: photo post or carousel, 1080×1350 JPEG per slide, plus an optional end card. A carousel must be exactly 5 images (the Make scenario posts 5).
- Fonts are in `assets/fonts/` (Rozha One, Hind, Kalam; SIL Open Font License). Logo: `assets/logo.png`.
- `assets/clips/`: the host's vertical clips (1080×1920, no audio, location data removed). `assets/photos/`: room photos and licensed place photos (EXIF removed).
- Check a reel: `ffprobe -v error -show_entries format=duration,bit_rate:format_tags -of compact out.mp4` (no location tag), and take stills with `ffmpeg -ss T -i out.mp4 -frames:v 1 still.jpg`.
