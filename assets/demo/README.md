# How the README animation is made

Everything on screen is the **real output** of `skills/appstore-review/scripts/preflight.py` and `explain.py`, run on the synthetic samples in `tests/` (fake bundle, fake signing data) and a made-up rejection letter (`rejection.en.txt` / `rejection.zh.txt`, not a real Apple message).

Two things are presentation only:
- `pace.py` prints the output line by line with short pauses so a viewer can follow it. It does not change, add or remove any character.
- `setup.sh` repairs four trivial Info.plist errors of the sample app, so the interesting findings (updater, signing, sandbox) come first. `--top 3` and `| head -n 16` shorten the output; both are visible in the animation.

Re-record (needs [vhs](https://github.com/charmbracelet/vhs), ttyd, Chrome/Chromium, ffmpeg, gifsicle):

```bash
assets/demo/record.sh          # writes assets/demo.gif, demo.mp4, demo.zh-CN.gif, demo.zh-CN.mp4
python3 assets/demo/make_social_preview.py   # needs Pillow; writes assets/social-preview.png
```

The install line on the last frame uses the repository address `moastar01/mac-appstore-review-kit` (set in `demo.en.tape` and `demo.zh.tape`). If the address ever changes, update it there and run `record.sh` again.
