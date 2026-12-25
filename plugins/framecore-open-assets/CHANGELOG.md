# Changelog

## 0.15.4, 2026-12-25

Trigger: a fresh-install test in which Open Assets did not start when a user asked for "small pictures" for a shop basket.

- Open Assets starts when someone asks in plain words for one icon, picture, photo or sound.

## 0.15.3, 2026-12-25

- The Codex installer reads a skill name written on the line after its key, so it no longer installs a second copy.

## 0.15.2, 2026-12-25

Trigger: the owner's full review of the plugins (Codex GPT-6.3 Astra analysis, reviewed patch by patch).

- Setup checks for an existing Open Assets skill under another folder name before installing.
- Other plugins can tell which four commands can return a task report.
- An invalid picture choice keeps the original list and gives a next step without switching sources.

## 0.15.1, 2026-12-23

Trigger: a fresh-eyes check of all five plugins (owner request 2026-12-23).

- The plugin description says in plain words what you get, and ends like the other companions': "Works standalone or as Creative Studio's asset companion."
- No change to the sources, the skill or the licence rules.

## 0.15.0, 2026-12-23

Trigger: owner request 2026-12-23 to compare the plugins with similar ones and bring in what is good. The comparison showed two gaps: no 3D models and no orchestra.

- New category `models`: KayKit (903 low-poly models in ten matching kits, CC0, with nine animated characters) and Polygonal Mind (about 890 props and environments, CC0; logos, adverts, partner pieces and posters left out). Both indexes are embedded, so a search makes no request.
- A model is saved as one self-contained GLB: a `.gltf` with its data and texture is joined, and invisible collision shapes that would show as grey boxes are taken out. The record keeps the original files' hashes, the triangle count, size, textures, skeleton and animation names.
- `sheet` draws 3D models too, without Blender or a browser.
- New source `vsco`: 2,963 orchestra samples (string sections, brass, woodwinds, harp, timpani), CC0.
- The skill knows how to work as one role of a team when another agent's brief asks for it. One agent stays the default.
- Checks: `tools/check.py`, a live check of the new sources, the Khronos glTF validator, three.js in a browser. Blender, ChatGPT, Codex and Claude apps: NOT_RUN.

## 0.14.0, 2026-12-23

Trigger: owner decision 2026-12-23 ("Tak, zrób paszport projektu"): the plugins should share one project file, so that the user explains the project once.

- The skill reads `framecore-passport.json` (contract `framecore-passport/1`, owned by Creative Studio) when the project has one: it searches for the chosen idea and look, and adds each kept file with its source and licence. Without the file nothing changes.
- Checks: `tools/check.py`. ChatGPT, Codex and Claude apps: NOT_RUN.

## 0.13.0, 2026-12-23

Trigger: owner request 2026-12-23 to review Open Assets as a new user and make it work better. Every example of the welcome was run for real; two of the findings were broken results, not wording.

- Fix: every Met Museum download failed with `unapproved_host`. The museum now serves its images from `images2.metmuseum.org`; that host is allowed.
- Fix: "old paper texture in 4K", the first example of the welcome, returned paintings and planks. Words such as texture, photo, icon, 4K and of are no longer sent to ambientCG, which requires every word, and the noun decides when nothing matches the whole phrase. The same request now returns paper surfaces.
- The file limit is 96 MiB instead of 64 MiB, with a longer time limit for large files: a 4K paper package (72 MB) was refused.
- New `search --brief` and `status --brief`: a short text list instead of the full record (a federated search for "old paper": 2.6 KB instead of 38 KB). The signed result file is unchanged.
- New `sheet`: a numbered contact sheet of up to 16 results, so a person can choose by eye. Previews are for choosing only and carry no asset record. Textures show their colour map.
- `--provider all` orders the merged results: eligible before blocked, title matches first.
- Fix: PhyloPic reported a failure when it had no match. Wellcome filled the list with works still in copyright; it now asks only for CC0, public-domain and CC BY items and offers the full-size JPEG.
- The skill has a table from need to source, and the README and installation guide are written for ordinary users.
- Maintainers: `tools/live_check.py` runs one real search and verify per source.
- Checks: `tools/check.py`; live check from Claude Code cloud, 21 of 28 sources complete. Commons, Library of Congress photographs, Finna, SMK, Incompetech and SFXMint refused this cloud address and the National Jukebox timed out once; from a home connection NOT_RUN. ChatGPT, Codex and Claude apps: NOT_RUN.

## 0.12.0, 2026-12-22

Trigger: owner request 2026-12-22 to evaluate Open Assets. A live check of all 29 sources and six ordinary asset jobs showed one job that ended without a file: Wikimedia Commons answered 429 to a cloud address, was asked three times and the job stopped with a question.

- `loc` also searches the Carol M. Highsmith Archive: tens of thousands of modern, mostly colour photographs of the United States that the photographer placed in the public domain, up to about 6600 px, with the credit line the Library asks for. Only items by Highsmith with the exact "No known restrictions on publication." advisory pass; artworks in the picture carry a warning. Results of both collections are ordered by how well the title matches. No new host.
- After a 429 or a challenge a provider is left alone for 15 minutes (longer when Retry-After asks for it). Calls in that time return the same error without a request.
- When the assistant, not the user, chose a provider that refuses, it now goes on with another documented provider of the same category and says which one refused. It still asks when the user named the provider, or when licence terms or media type would change.
- `archive` lists the files of an item that match the query first; before, only the first eight by name were offered.
- The file limit is 64 MiB instead of 32 MiB; the National Park Service thunderstorms (37 to 42 MB) were refused before.
- The plugin README no longer says twenty providers.
- Checks: `tools/check.py`; live search and verify in Claude Code cloud (lighthouse photo 3291 x 2580, storm MP3 37 MB). Commons, Finna, SMK and Incompetech refuse this cloud address; from a home connection NOT_RUN. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.11.0, 2026-12-22

Trigger: owner request 2026-12-22 to check Open Assets and add more sound sources.

- New provider `usc`: the USC sound-effect libraries on the Internet Archive (180 items labelled CC0; Hollywood effects from the 1930s to the 1980s). Each result is one recording with MP3, FLAC and WAV.
- New provider `nps`: 312 public-domain field recordings from the Yellowstone and Rocky Mountain sound libraries. New host `www.nps.gov`.
- New provider `vcsl`: 4,231 CC0 instrument and percussion samples, pinned commit.
- Fix: with `--provider all`, one failing provider no longer discards every other result; failures are listed in `failed_providers` and in the envelope warnings. A provider named directly still fails the command.
- Fix: `nasasvs` is on hold. NASA moved the site to `science.nasa.gov/svs/` and removed the API, so every search failed with `unapproved_host`.
- `cc0-beats` was checked and not added: the repository and its page return 404.
- Checks: `tools/check.py`; live search, verify and download for the three new providers in Claude Code cloud. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.10.0, 2026-12-07

Trigger: owner request 2026-12-07 ("Tak, dopisz to do Opena") to add Josh W. Comeau's Button Sounds as a sound-effect source.

- New provider `buttonsounds`: 55 recorded clicks and toggles (keyboards, mice, gamepads, switches, latches; two synthesised) from `joshwcomeau/button-sounds`, MIT, pinned to commit `0bd72bd` (npm 1.0.2). The names, categories and pair counts are embedded, so a search makes no request; WAV (48 kHz) and MP3 (192 kbps) variants come from `raw.githubusercontent.com`. Every record names the author and carries the copyright notice to keep with shipped files. No audio is added to the repository.
- Each upstream file is a sprite (1000 ms silence, then press samples every second and release samples 200 ms later); variants record the layout in `sprite`. New command `runtime.py slice` cuts a downloaded sprite into single 24-bit WAV pieces, each decoded, hashed and given its own sidecar with the inherited licence and a `derived_from` record. No network; never overwrites; refuses a file whose bytes differ from its sidecar.
- 26 providers, 40 provider/category paths. No new network host.
- Checks: `tools/check.py` passes; new provider and slicing tests (real FFmpeg on a generated sprite). Live search, verify, download and slice in Claude Code cloud. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.9.1, 2026-11-29

Trigger: two independent audits of the five FrameCore Works repositories (2026-11-29), each finding checked at the source first.

- `references/contract.md` names the eight categories (icons and fonts since 0.8.0; it said six). `references/provider-index.md` lists Iconify and Fontsource, so the table holds all 25 providers.
- `providers/kenney.md` describes what happens when a third-party mirror disappears (HTTP 404, typed refusal, no file written, other SFX providers instead). A per-file hash list was not added: a raw URL pinned to a commit cannot serve other bytes, and every download is already decoded and hashed into its provenance record.
- The `--requester` example names a current Studio version instead of 1.151.0.
- CI runs `claude plugin validate --strict` (Claude Code 2.1.296, as in the other repositories) for the plugin and the marketplace. The README lead no longer opens with the 0.2.1 hosted receipt; the validation records and first-package history are linked, with a handover in `docs/`.
- Not changed after checking: `tools/check.py` already stops with a clear message when PyYAML is missing (a documented development requirement in `requirements-dev.txt`; the plugin CLI does not use it). The Codex route through Creative Studio's marketplace is the guide's single documented Codex route.
- Checks: `tools/check.py` passes. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.9.0, 2026-11-18

Trigger: owner requests 2026-11-18 ("Dodaj jak najwięcej efektów Kenney, OpenGameArt", "sprawdź Sonniss", "znaleźć więcej dostawców dźwięków") to cover sound effects for reels in any format; the gaps came from the 2026-11-18 review of a third-party SFX library (impact, glitch, riser, whoosh).

- New provider `kenney`: six Kenney CC0 audio packs (UI Audio, Interface Sounds, Impact Sounds, Sci-Fi Sounds, Digital Audio, RPG Audio), 467 files, read from GitHub mirrors pinned to the reviewed commits. kenney.nl disallows AI agents in its robots.txt, so the module never contacts it; CC0 allows redistribution. File names are embedded in the module, so a search makes no request; a small synonym map covers reel vocabulary, and synonym-only matches for riser, transition, glitch and typing carry an "approximate match" warning. No audio files are added to the repository.
- New provider `sfxkit`: Wyzowl's SFX Kit, 320 CC0 sound effects made for videos (whooshes, swipes, reverse whooshes, risers and fallers, impacts, cinematic hits, booms, pops, typing, notifications, logo stings), synthesised by code. One request reads the pinned `sounds.json`; records carry use and avoid notes and the sync point.
- New provider `adbertiser`: Adbertiser SFX, 408 CC0 sound effects for reels and ads (whooshes, transitions, risers, glitches, typing, cash register, cinematic hits, stingers), synthesised from the repository's generator. New repository (November 2026), pinned to the reviewed commit.
- Whooshes, risers and cinematic hits are no longer a gap. 25 providers, 39 provider/category paths. No new network host (all three use `raw.githubusercontent.com`).
- Not added: OpenGameArt (robots.txt disallows Claude, Claude Code, Codex and other agents on the whole site) and the Sonniss GDC bundles (commercial use without credit is allowed, but only as multi-gigabyte ZIP parts, and the licence bars supplying the sounds as a service).
- Checks: `tools/check.py` passes; new regression test. Live search, verify and download in Claude Code cloud. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.3, 2026-11-14

Trigger: the owner approved ("Tak", 2026-11-14) a fuller welcome text with no link to another plugin; 0.8.2 carried an earlier draft.

- `assets/startup-welcome.en.md` and the embedded copy in `SKILL.md` now hold the approved text: what Open Assets does, four kinds of material, the licence note (commercial-use sources, no accounts, credit and Content ID warnings), four numbered examples and a closing request.
- `welcome_test.py` checks bullets and numbered examples instead of bold bullets.
- Checks: `tools/check.py` passes. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.2, 2026-11-14

Trigger: owner request 2026-11-14 ("dodać stałe powitanie", then "Rozpisz lepiej każde powitanie. I nie dawaj odnośnika do głównej wtyczki"): a bare invocation got a two-line improvised answer that differed between hosts.

- A fixed English welcome, `skills/open-assets/assets/startup-welcome.en.md`: what Open Assets finds (photos and illustrations, textures and graphics, icons and fonts, music and sound effects, video), the licence record, four example requests and one closing question. No link to another plugin.
- `SKILL.md` embeds the same text in a new "Welcome" section with the rule: on a bare invocation output only the welcome, copied exactly in English or translated in full into the user's language, then wait.
- New `tests/welcome_test.py` checks that the embedded block is byte-identical to the asset and keeps its shape; `tools/check.py` runs it.
- Checks: `tools/check.py` passes. ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.1, 2026-11-14

Trigger: the owner's end-to-end test of 2026-11-13: Kevin MacLeod's CC BY 4.0 "Pixelland" (Incompetech) was muted on Pinterest, while only the Incompetech and Internet Archive records warned about Content ID; Commons and National Jukebox music carried no warning.

- Every `music` record now carries one platform warning, added in `core.asset`: platforms detect music and can mute the film or file a claim even under a free licence; tell the user before it goes into a published film. The Incompetech and Internet Archive music records no longer carry their own Content ID line, so the warning appears once. The skill and the Incompetech dossier say so.
- Checks: `tools/check.py` passes; new regression test. Live searches: not repeated (no provider request changed). ChatGPT Work, Codex and Claude apps: NOT_RUN.

## 0.8.0, 2026-11-12

Trigger: owner decision 2026-11-12 ("Tak, dodaj Open Assets, Iconify i Font Source") on the two candidates the 0.7.0 research left for his decision.

- New categories `icons` and `fonts`. New providers `iconify` (icons from open-licensed sets) and `fontsource` (OFL, Apache and MIT web fonts, pinned CDN files, Polish needs `latin` and `latin-ext`). 22 providers, 36 provider/category paths.
- Licence policy: SPDX identifiers are now understood (MIT, ISC, Apache-2.0, BSD, OFL-1.1, CC0, CC BY, CC BY-SA); permissive and CC BY licences require a named creator. GPL, NC, the Ubuntu Font Licence, Remix Icon and sets without an author stay blocked. Logo sets are `review_jurisdiction` (trademark).
- Safety: new SVG decoder (static, self-contained SVG only) and font decoder (WOFF/WOFF2 header, FreeType load); `download` checks that icons are vector and fonts are fonts. The shared task contract is unchanged (`media_kind` is a free string).
- Allowlist: `api.iconify.design`, `api.fontsource.org`, `cdn.jsdelivr.net` (`docs/CLOUD_NETWORK.md`).
- Evidence: live search and download in a Claude Code cloud container; five new regression tests with trimmed live fixtures. ChatGPT Work: NOT_RUN.

## 0.7.0, 2026-11-12

Trigger: owner request 2026-11-12 to add the new sources from the "Nowe źródła dla Open Assets" research (about 270 sources checked; report in the project files) to the plugin and publish.

- New providers: `archive` (Internet Archive; whitelisted collections only; music, sfx, audio, video), `jukebox` (LoC National Jukebox, recordings before 1923, `review_jurisdiction`), `nasasvs` (NASA SVS stills and videos, `review_nasa`), `metasound` (Meta Open Sound, Oculus Audio Pack, CC BY 4.0 with the fixed credit) and `uisfx` (UI SFX, CC0). 20 providers, 34 provider/category paths.
- Licence safety: Internet Archive licence labels are declared by the uploader, so the module never searches the whole archive and re-checks the returned `licenseurl` against the policy. GitHub-hosted sources are pinned to reviewed commits.
- Allowlist: `svs.gsfc.nasa.gov` and `raw.githubusercontent.com` are new (`docs/CLOUD_NETWORK.md`); `archive.org` and the LoC hosts were already listed.
- Not included, by decision of the research: National Screening Room (MP4 copies mostly over the 32 MiB cap), Citizen DJ (audio on the shared `s3.amazonaws.com` host), Getty, Polona (POST search), National Gallery of Art (CSV only), ESO and ESA/Hubble (feed only), Iconify and Fontsource (need new categories and licence classes). They stay in the report for a separate owner decision.
- Evidence: live search, download and full decode in a Claude Code cloud container for each new provider (NASA SVS: a still; its videos rarely fit the cap). ChatGPT Work: NOT_RUN. Tests: five new regression tests with trimmed live fixtures.

## 0.6.0, 2026-11-11

- NASA audio: the existing NASA adapter searches `media_type=audio` (owner decision 2026-11-11, research DR-04), at most three records per search, smallest renditions first, duplicate manifest rows removed; `review_nasa` unchanged. 25 provider/category paths.
- Tests: fixture test for audio search, rendition order and review status (replaces the photos/video-only test). Live audio search and manifest read 2026-11-11; audio download/decode on a host NOT_RUN.

## 0.5.0, 2026-11-06

Trigger: owner request 2026-11-06 to add Pinterest (terryso/mcp-pinterest) to Open Assets as a source of references,
clearly separated from the free sources for commercial use; delivered as a pull request at the owner's request.

- New skill section 6 and `references/reference-sources.md`: Pinterest as a reference-only source (moodboard, style
  research, reference pack), used through the optional Toolbox connector `pinterest-references`. Kept pins go to
  `references/pinterest/` with a `.reference.json` (pin link, author or `Unknown`, query, date, "not cleared").
- No runtime change: Pinterest is not in `providers.json` and the runtime never calls it. Without the connector the
  skill says so and continues.
- Checks: `tools/check.py`. Host behaviour: NOT_RUN.

## 0.4.3, 2026-11-06

Trigger: the owner asked to add Incompetech after the 2026-11-06 Deep Research review of new free sources ("dołącz do Open Assets, jeśli pasuje na 100%"); music was the catalogue's largest gap (Commons only).

- New provider `incompetech` (music): Kevin MacLeod's catalogue under CC BY 4.0 through the public `pieces.json`
  and direct MP3 files, no account or key. Records carry BPM, feel and instruments on the variant, the site's
  required credit and a Content ID warning. Pieces over the 32 MiB cap (30 of 1,443, up to 141 MB) are skipped.
- Allowlist: `incompetech.com` (`docs/CLOUD_NETWORK.md`).
- Evidence: live search, download and full decode in a Claude Code cloud container (dossier). ChatGPT Work: NOT_RUN.
- Checks: `tools/check.py` passes; new regression test with an observed catalogue fixture.

## 0.4.2, 2026-11-04

Trigger: GPT Astra external audit 2026-11-04 (Open Assets 0.4.1 at `b15c35a`), each finding checked in the source.

- `contract.md` said every command accepts the envelope flags; only `status`, `search`, `verify` and `download` do
  (`domains` and `reach` are read-only helpers with no envelope). Audit ORCH-08.
- The Commons dossier still said only JPEG was tested; the 0.2.0 ChatGPT Work qualification covered all six
  packaged categories, and the dossier now says so. Audit ASSET-002 (the index was right).
- Repository: the README's "If search fails" explains that `reach` checks a connection only, not an HTTP answer
  (401, 403, 429, CAPTCHA or proxy refusals still happen), and asks before switching provider. Audit ASSET-001.
  CI pins Pillow 13.0.0 and its actions to full commits (`6eacf91`).
- Checks: `tools/check.py` passes. Host reruns: NOT_RUN.

## 0.4.1, 2026-10-31

Trigger: the 2026-10-31 Codex desktop retest of 0.3.1 (report U6, U12, U13).

- The native Codex entry quotes the runtime path in its `status --host codex` command, so a bundle under a
  folder such as `Codex&Claude` or with spaces no longer breaks in the shell (exit 127). `INSTALL.md` quotes
  the same command.
- Poly Haven records read `/info/{id}` and name the asset's authors as creator and its display name as title;
  the "Assets provided by Poly Haven" service credit stays.
- Commons sound-effect searches look in `deepcat:"Sound effects"` first. When that finds nothing, the plain
  audio search runs and each result carries a warning that it may be speech or music.



Trigger: in a Claude Code cloud thread Open Assets failed because the default network policy blocks the
provider hosts, and the runtime reported only a generic `transport_error`.

- New `reach` command: opens one connection to port 443 of each provider host (through the host's proxy
  when set), sends no HTTP request, and reports reachable/blocked providers, the blocked hosts, the full
  allowlist and workaround advice.
- New `domains` command: prints every reviewed provider host once, one per line, ready for a network allowlist.
- A proxy refusing the tunnel (403/407) now fails with `network_blocked` (envelope status `blocked`) and a
  `next_action` that says not to retry and offers the three workarounds.
- The skill runs `reach` before the first search and explains a block in one or two sentences.
  Repository guide: `docs/CLOUD_NETWORK.md`.

## 0.3.1, 2026-10-30

- `status` accepts an optional `--host` and then reports readiness only for that host; without it the output is
  unchanged. The installation guide's `status --host codex` step now works (it exited with code 2 in 0.3.0).
- Repository tool `tools/install_codex.py` (`plan`/`install`/`verify`, no network) installs one native
  `open-assets` entry in a Codex skill scope backed by the complete plugin bundle, like Creative Studio and Toolbox.
- The plugin README carries the one-step Claude Code install line.

## 0.3.0, 2026-10-29

- Optional `framecore-task-result/1` envelope (`--envelope-out`, `--task-id`, `--requester`, `--owner`) defined by
  the shared schema in `contracts/`, and a `capabilities.json` discovery manifest. Stdout and existing flags are unchanged.
- The `.asset.json` sidecar adds `host`, `model`, `runtime_version`, `fingerprint`, `search_utc`, `search_query`,
  `task_id`, `trace_sha256` and `hash_source`; existing fields are unchanged.
- A technical-only verification no longer unlocks a production `download`.
- Handoff text names Toolbox's built-in Earshot capability instead of a separate Earshot plugin path;
  repository URLs point to this repository; the contract lists every error code.

## 0.2.1, 2026-10-28

Only confirmed providers and media categories are distributed. The registry, provider dossiers and
CLI choices match the fourteen implemented providers; unused media handling is removed.
Per-asset rights checks, current-host verification and Studio/Earshot handoffs remain unchanged.

## 0.2.0, 2026-10-28

Four newly qualified image providers, host/category proof binding, provider pacing and media-type checks. Real Work validation and provenance handoff to Earshot/Studio.

## 0.1.1, 2026-10-28

- Align all three manifest licence declarations with the bundled Apache-2.0 licence.
- Guard the manifest agreement in the package regression test.
- Use OS-owned provider locks so completed or interrupted processes do not leave a permanent busy state; retain serial request pacing and reject real concurrency.

## 0.1.0, 2026-10-28

Owner-authorized creation of FrameCore Open Assets, using Earshot's Claude/ChatGPT/Codex packaging pattern.

- One sourcing skill, three consistent manifests, a portable Python CLI and ten separate provider adapters.
- Provider dossiers record official source URLs and reading dates.
- Per-asset rights gates, local host/category verification, signed search results, serial identified requests,
  HTTP cache controls, bounded downloads, full media decoding and provenance sidecars.
- No automatic source switching, paid generation, credentials, scraping or protection bypass.
- Source/package tests and actual Work CLI tests are distinct from fresh installed-client and Claude evidence.
