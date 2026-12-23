# Validation

## 0.15.0 source (2026-12-23)

Claude Code cloud container. Live: `vsco`, `kaykit`, `polygonalmind` and `vcsl` each searched, downloaded and verified a file. An animated knight, a couch joined from three files and a rock shelter with its collision shape removed: 0 errors in the Khronos glTF validator (2.0.0-dev.3.10). Contact sheets for "christmas tree" and "retro computer" drawn and looked at: shapes are right, detailed textures look coarse, one file over 16 MB was skipped with a reason. The same three files opened in three.js 0.170 in Chromium: textures right, the knight ran with his own animation. Blender, ChatGPT, Codex and Claude apps: NOT_RUN. `python3 tools/check.py`: see the commit.

## 0.14.0 source (2026-12-23)

Claude Code cloud, headless Opus 5.6, a sample project with a passport: "find a photo of the sky for this project" planned the search from the passport's lighthouse idea, named the locked fields and said it would add the file with its licence. The search itself did not run (no permission in that session). With "run nothing" in the request the assistant answered without loading the skill, so without the passport. ChatGPT, Codex and Claude apps: NOT_RUN.

## 0.13.0 source (2026-12-23)

Claude Code cloud container. `tools/live_check.py`: 21 of 28 sources searched and verified a file. Not complete from this address: `commons` and `sfxmint` (429), `loc` (429 challenge), `finna` (403 challenge), `smk` and `incompetech` (connection reset), `jukebox` (timeout; it worked earlier the same day). "Old paper texture in 4K": Paper006 4K-JPG, 71,906,551 bytes, 6 images decoded. The README contact sheet is a real `sheet` output. Home connection, ChatGPT, Codex and Claude apps: NOT_RUN. `python3 tools/check.py`: see the commit.

## 0.12.0 source (2026-12-22)

Live in a Claude Code cloud session on 2026-12-22, all 29 registry entries with their smoke query: 24 returned licensed results; `commons` answered 429, `finna` a Cloudflare challenge, `smk` and `incompetech` reset the connection, `nasasvs` is on hold. After the change: `loc` "lighthouse coast", "coffee shop" (Highsmith) and "Billie Holiday portrait" (Gottlieb) each returned three eligible photographs; one lighthouse photograph was verified and decoded (3291 x 2580, 0.7 MB). A second `commons` search sent no request. `nps` thunderstorm verified (MP3, 36.9 MB, 25.6 min), above the earlier 32 MiB limit. Three plugin jobs in Claude Code with Opus 5.6: a lighthouse photograph for a poster was found and saved after Commons refused (before the change the same request ended without a file); a named Commons request stopped and asked; a modern café video was reported as a gap with one Commons call instead of three. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.11.0 source (2026-12-22)

New providers `usc`, `nps` and `vcsl`. Live in a Claude Code cloud session on 2026-12-22: "door slam" (MP3, 22.6 s), "elk bugle" (MP3, 10.9 s) and "snare hit" (WAV, 0.9 s) searched, verified and fully decoded. A live search of every earlier provider the same day: `nasasvs` broken (site moved, now on hold); `commons` answered 429, `finna` a Cloudflare challenge, `smk` reset the connection and `jukebox` timed out from this cloud container (not retried, not changed; behaviour elsewhere unknown); the others returned results. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.10.0 source (2026-12-07)

New provider `buttonsounds` (Button Sounds by Josh W. Comeau, 55 MIT sprites from the pinned `raw.githubusercontent.com` tree) and the `slice` command. Live in a Claude Code cloud session on 2026-12-07: "keyboard typing" search and verify (WAV, asus-kbd-hard, 5.6 s) and "toggle switch" search and download (MP3, guitar-toggle-off, 7.0 s), both fully decoded, MIT, eligible; `slice` cut both into audible pieces (press 0.19 s, release 0.79 s, peaks -4 to -20 dBFS). `tools/check.py` passes. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.9.1 source (2026-11-29)

Documentation and CI only; no provider or runtime behaviour changed. `tools/check.py` and `claude plugin validate --strict` (Claude Code 2.1.332, plugin and marketplace) pass in the Claude cloud sandbox. No live search was needed. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.9.0 source (2026-11-18)

New providers `sfxkit` (Wyzowl SFX Kit, 320 CC0 files) and `adbertiser` (Adbertiser SFX, 408 CC0 files), each read from its pinned `raw.githubusercontent.com` catalogue: "whoosh", "riser", "cinematic hit", "typing", "glitch" and "money" returned matching records, and one WAV per provider was verified and downloaded (0.25 s, 1.3 s), fully decoded. New provider `kenney` (six Kenney CC0 audio packs, 467 files, through GitHub mirrors pinned to reviewed commits; kenney.nl is not contacted). Live in a Claude Code cloud session on 2026-11-18: "glitch" search and verify (WAV 0.02 s) and "impact metal" search and download (OGG 0.17 s), both fully decoded, CC0, eligible. `tools/check.py` passes. OpenGameArt was not added: its robots.txt disallows Claude and other AI agents on the whole site. Sonniss GDC bundles were not added: multi-gigabyte ZIP parts only, and the licence bars supplying the sounds as a service. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.3 source (2026-11-14)

Approved welcome text replaces the 0.8.2 draft; same byte check. Hosted ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.2 source (2026-11-14)

Fixed bare-invocation welcome; the embedded copy is byte-checked against the asset by `welcome_test.py`. No provider request changed. Hosted ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.1 source (2026-11-14)

One warning on every music record (no provider request changed). Offline tests only; live searches not repeated. Hosted ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.0 source (2026-11-12)

`iconify` (icons) and `fontsource` (fonts). Live in a Claude Code cloud container (open network): "home" and "github" icon searches returned eligible records and one SVG was downloaded and decoded as vector; "oxanium polish" returned an OFL-1.1 font with 8 variants, the TTF decoded through FreeType and the WOFF2 header validated. Hosted ChatGPT Work update, Work search/download, Codex and Claude apps: NOT_RUN. `python3 tools/check.py`: see the commit.

## 0.7.0 source (2026-11-12)

Five new providers from the 2026-11-12 research: `archive`, `jukebox`, `nasasvs`, `metasound`, `uisfx`. Live in a Claude Code
cloud container (host `claude_code`, open network): each category was searched; `verify` downloaded and fully decoded one
file per provider (archive: music MP3 3.3 MB, sfx MP3 4.1 MB, video MP4 10.9 MB; jukebox: MP3 3 min; metasound: OGG 1.2 s;
uisfx: MP3 0.6 s; nasasvs: JPEG 1024x576). NASA SVS photos search returned records; no SVS video within the 32 MiB cap was found for the queries
tried, and the National Screening Room (films are mostly over the cap) was left out. Hosted ChatGPT Work update, Work
search/download, Codex and Claude apps: NOT_RUN. `python3 tools/check.py`: see the commit.

## 0.6.0 source (2026-11-11)

NASA audio added to the existing adapter. `python3 tools/check.py` and `python3 tools/package.py`: see the commit. Live: one audio search and two manifests read on 2026-11-11 (no download). Audio download/decode on a host, ChatGPT Work, Claude and Codex installs: NOT_RUN.

## 0.5.0 source (2026-11-06)

Documentation and skill text only: Pinterest as a reference-only source through the optional Toolbox connector; no
runtime or provider change. `python3 tools/check.py`: see the commit. Connector use from Open Assets, hosted ChatGPT
Work update, Codex and Claude apps: NOT_RUN.

## 0.4.3 source (2026-11-06)

New Incompetech music provider. Live in a Claude Code cloud container (host `claude_code`, default network
policy): `search --provider incompetech --category music --query "calm piano"` returned three eligible CC BY 4.0
records; `verify` downloaded "Grand Dark Waltz Trio Vivace" (3,449,364 bytes) and decoded it fully (172.4 s MP3).
`python3 tools/check.py`: see the commit. Hosted ChatGPT Work update and Work search/download, Codex and Claude
apps: NOT_RUN.

## 0.4.2 source (2026-11-04)

Documentation fixes from the GPT Astra audit (see `plugins/framecore-open-assets/CHANGELOG.md`); no runtime code
changed. `python3 tools/check.py` passes in a Claude Code cloud container (Python 3.13, Pillow 13.0.0). Hosted
ChatGPT Work update, Codex and Claude apps: NOT_RUN.

## 0.4.1 source (2026-10-31)

Execution environment: Claude Code cloud container, Linux, provider hosts blocked. New offline tests (quoted
Codex status command with `&` and a space, Poly Haven author credit from a fixture shaped by the published
OpenAPI schema, Commons sound-effect filter and fallback) failed on 0.4.0 and pass on 0.4.1. Live Poly Haven
`/info` and Commons `deepcat` responses, Codex, Claude apps and the hosted ChatGPT Work update: NOT_RUN.

## 0.4.0 source (2026-10-30)

Execution environment: Claude Code cloud container, Linux, default network policy. Before (0.3.1 code path): a proxy refusal of a Commons search surfaced as
`transport_error` (`Tunnel connection failed: 403 Forbidden`). After: `runtime.py reach` reported
`network: blocked`, no ready providers and 32 refused hosts; the same search failed with `network_blocked` and the
workaround `next_action`. `python3 tools/check.py`: PASS (runtime 20, providers 7, package 4, contract 17, network 7, Codex installer 4 tests; reproducible ZIP; extracted runtime status); `network_test.py` uses a local fake proxy and makes
no provider calls. Behaviour after an allowlist change, Codex, Claude apps and the hosted ChatGPT Work update: NOT_RUN.

## 0.3.1 source (2026-10-30)

Fixes from the 2026-10-30 fresh-install test of Studio, Toolbox and Open Assets. Execution environment: Claude Code on macOS, Python 3.9.6 for `tools/check.py`, Python 3.13 for the extracted runtime. `python3 tools/check.py`: PASS (runtime 20, providers 7, package 4, contract 17, Codex installer 4 tests; reproducible ZIP; extracted runtime status). Smoke test: `tools/install_codex.py install` then `verify` into fresh absolute paths: FILES_VERIFIED, 65 files; `runtime.py status --host codex` from the bundle: 0.3.1, host results for `codex` only; `verify` still passes after the runtime wrote `__pycache__`. Codex session activation, hosted ChatGPT Work update to 0.3.1 and live provider requests: NOT_RUN.

## 0.3.0 source (2026-10-29)

Execution environment: Claude Code cloud container, Linux, Python 3.13.17, Pillow 12.3.0, FFmpeg present. `python3 tools/check.py`: PASS (runtime 19, providers 7, package 4, contract 17 tests; reproducible ZIP; extracted runtime status). Hosted ChatGPT Work update to 0.3.0: pending (owner step, see the Creative Studio repository's update prompt). Installed-client tests in Claude and Codex: NOT_RUN. Live provider requests: NOT_RUN.

## Initial standalone import (0.2.1)

Date: 2026-10-28. Execution environment: ChatGPT Work, Linux, Python 3.12.14, Pillow 12.3.0, PyYAML 6.0.3.

| Check | Result |
| --- | --- |
| All 61 plugin files compared to Plugin Creator source | PASS, exact bytes |
| Current hosted release rechecked after import | PASS, still 0.2.1 and the same release ID |
| Runtime regression suite | PASS, 19 tests |
| Provider regression suite | PASS, 7 tests |
| Package regression suite using this repository's marketplace | PASS, 4 tests |
| JSON, skill/agent YAML, manifest/version agreement and local Markdown links | PASS |
| Deterministic single-plugin ZIP, byte comparison and CRC | PASS |
| Runtime `status` from the ZIP extracted outside the repository | PASS, 14 providers, network NOT_RUN |
| GitHub-hosted CI execution | Not established by this local check |
| Fresh installed-client execution in Claude or Codex | NOT_RUN |
| Live provider searches and downloads in this extraction task | NOT_RUN |

The 30 regression tests use fixtures, mocks and temporary files. Logs describing synthetic HTTP requests come from mocked-client tests. They do not establish current live service availability or per-asset reuse clearance. Existing provider dossiers retain their historical evidence dates; this import does not renew that evidence.

Run `python3 tools/check.py` from the repository root to reproduce the source, test and packaging checks. The standalone wrapper does not alter the imported runtime or skill.
