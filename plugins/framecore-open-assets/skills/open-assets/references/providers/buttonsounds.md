# Button Sounds (MIT recorded clicks and toggles)

Sources: [repository](https://github.com/joshwcomeau/button-sounds) (README, LICENSE, `docs/raw-audio-files.md`, `package/src/core/sprite-data.ts`, `package/audio/`, `package/assets/`) at commit `0bd72bd34e58ad6a7f2c1d4f2e42102b6bc62802` (npm `button-sounds` 1.0.2, pinned). Read 2026-12-07.

55 multi-sampled clicks and toggles recorded by Josh W. Comeau in one acoustically treated room: mechanical and laptop keyboards (keys, space, shift, a knob), mice and a trackball, gamepad buttons (PS5, Steam Deck, Beatmania IIDX), toggles and switches (guitar toggle, KVM switch, lock open and closed), latches, a dice popper and small remotes. `synth-on` and `synth-off` are synthesised. Files: lossless WAV (48 kHz, stereo, 32-bit float, about 2 to 3.5 MB) and MP3 (192 kbps, under 0.25 MB); the WAV is variant 0, the MP3 variant 1.

Licence: MIT (`Copyright (c) 2026-present Josh Comeau`); the upstream docs state that the audio files are released under it. Commercial use is allowed. Keep the copyright notice and the MIT permission text with any copy of the sound files you hand over or publish as files (the `.asset.json` sidecar records both); a credit inside a finished film is not required. The runtime treats MIT as eligible only with a named author, which this provider always supplies.

No account or key. The 55 names, their upstream category and their pair counts are embedded in the module, so a search makes no request; query words are matched against the name, the title and the category (keyboard, mouse, gamepad, toggle, misc, with synonyms such as typing, controller, switch). A download reads one file from `raw.githubusercontent.com` at the pinned commit. Two further files in the upstream folders (`bonus-synth-cracks-trills`, `lock-closed-old`) have no sprite data and are not offered.

Sprite layout (`button-sounds/1`, recorded in each variant's `sprite` field): 1000 ms of silence, then press ("down") samples at 1000, 2000, ... ms lasting 190 ms, each followed by a release ("up") sample 200 ms later lasting 790 ms; 4 to 8 pairs per sound. The last release can be shorter when the file ends early. To get single files, run on the downloaded file:

```bash
python3 <runtime> slice --source <file.wav> --out-dir <new folder> --samples all
```

`--samples down1,up1` picks segments. Each piece is a 24-bit WAV with a 4 ms fade-out, decoded and hashed, with its own sidecar that keeps the licence, creator and source and adds `derived_from` (parent hash, segment, start and length). Existing files are never overwritten. Slicing needs FFmpeg and makes no network request.

Live check 2026-12-07 (Claude Code cloud): "keyboard typing" and "toggle switch" searches returned MIT, eligible records; one WAV (asus-kbd-hard, 5.6 s) verified and one MP3 (guitar-toggle-off, 7.0 s) downloaded, both fully decoded; both sliced into audible pieces (press 0.19 s, release 0.79 s). ChatGPT Work and Codex: NOT_RUN.
