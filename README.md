# FrameCore Open Assets

Standalone asset-sourcing plugin for **ChatGPT Work, Codex and Claude**, maintained by FrameCore Works. Find media through documented public APIs, check each asset's rights, and download verified files with source and attribution records.

**Current plugin version: 0.12.0.** This repository adds its own installation guide, single-plugin marketplace, validation, reproducible packaging and CI. Creative Studio, FrameCut and FrameCore Works Toolbox (its built-in Earshot capability imports eligible audio) are optional consumers of its provenance records; none is required to run this plugin. Callers can ask for a shared `framecore-task-result/1` envelope and read `capabilities.json` to discover what it offers.

> **Working in a cloud session (Claude Code on the web or phone, a cloud container)?** Media sites are often blocked there by default. Before your first search, ask the assistant to run `runtime.py reach` (or run the command under [If search fails](#if-search-fails)); it shows in a few seconds which providers this environment can reach and prints the list of domains to allow.

## Start here

- [Installation and local use](INSTALL.md) (ChatGPT Work: install OpenAI's Plugin Creator first, see [ChatGPT Work](INSTALL.md#chatgpt-work))
- [Provider coverage](plugins/framecore-open-assets/skills/open-assets/references/provider-index.md)
- [Commands and output contract](plugins/framecore-open-assets/skills/open-assets/references/contract.md)
- [Development and release workflow](CONTRIBUTING.md)
- [Validation records](docs/VALIDATION.md) and the [history of the first hosted packages](docs/SOURCE_SYNC.md)
- [Latest handover](docs/handover-2026-12-22.md)
- [Plugin changelog](plugins/framecore-open-assets/CHANGELOG.md)

From the repository root, inspect local capabilities without a network request:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py status
```

Python 3.10+ runs the CLI. Pillow verifies images and texture packages; FFmpeg and FFprobe verify audio/video. Search and download also require permitted network access; `runtime.py reach` shows which providers this environment can connect to, and [cloud containers](docs/CLOUD_NETWORK.md) lists the hosts to allow. Installation alone does not establish provider readiness.

### If search fails

Most failed searches are a network policy, not a broken plugin. Run:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py reach
```

`reach` only opens a connection (TCP, or CONNECT through a proxy); it sends no HTTP request. So:

- `reachable`: the host accepts connections. That does not prove the search works: the real request can still get HTTP 401, 403 or 429, a CAPTCHA page or a proxy refusal. Read the error the search itself returned and follow it (for 429, wait; never retry in a loop), and ask before switching to another provider or category.
- `blocked` (or a search error `network_blocked`): your environment refuses those hosts. Add the `allowlist` that `reach` prints to the environment's allowed domains (`runtime.py domains` prints the same list); [cloud containers](docs/CLOUD_NETWORK.md) shows where for Claude Code cloud. Then start a new session.
- `unreachable` or `unknown` for one provider: no connection was made; the provider may be down, or a local DNS or proxy problem may be in the way. The other providers can still work.

## Providers and boundaries

The release contains 28 active providers with 44 provider/category combinations (NASA Scientific Visualization Studio is on hold): Wikimedia Commons, The Met, Cleveland Museum of Art, Rijksmuseum, Library of Congress (Gottlieb jazz portraits and Carol M. Highsmith's modern photographs of the United States), NASA, LibriVox, Finna, Wellcome Collection, ambientCG, PhyloPic, Poly Haven, SMK, SFXMint, Incompetech (music by Kevin MacLeod, CC BY 4.0), the Internet Archive (whitelisted collections: Musopen, netlabels, Open Goldberg Variations, radio aporee field recordings, Sita Sings the Blues), the Library of Congress National Jukebox (recordings before 1923), Meta Open Sound (Oculus Audio Pack, CC BY 4.0) UI SFX (CC0 interface sounds), Kenney audio packs (467 CC0 game sound effects through pinned GitHub mirrors), SFX Kit (320 CC0 video sound effects by Wyzowl) Adbertiser SFX (408 CC0 reel sound effects) and Button Sounds (55 recorded clicks and toggles by Josh W. Comeau, MIT, cut into single samples with `runtime.py slice`), Iconify (icons from open-licensed sets) Fontsource (OFL, Apache and MIT fonts), the USC vintage Hollywood effect libraries (CC0, Internet Archive), the US National Park Service sound libraries (wildlife, water, weather; public domain) and VCSL instrument samples (CC0). Each has a separate adapter and rights rules. Contemporary stock footage, creative LUTs and film-grain overlays remain gaps.

The runtime preserves source, creator, licence, attribution, file hash and decoder evidence. It blocks unknown or unsupported rights and checks the current host before routine downloads. Provider eligibility is separate from permission to reuse an individual asset. See the skill and provider dossiers for the operational rules.

There is no hosted MCP server or API credential requirement. Public provider requests leave the executing host; the runtime does not upload client media. Keep downloaded assets, cache, signing keys and readiness records outside the plugin and Git repository.

### Reference-only sources: Pinterest

Pinterest is **not** one of the providers above and nothing from it is cleared for finished work. Since 0.5.0 the
skill describes it as a separate, reference-only source for moodboards, style research and reference packs, used
through the optional Pinterest connector (FrameCore Works Toolbox entry `pinterest-references`, a pinned local MCP
server that needs Google Chrome and Node.js; no account or key). Kept pins are saved under `references/pinterest/`
with a `.reference.json` naming the pin link and author, apart from licensed assets. Open Assets never calls the
connector itself, and works the same without it. Details: [reference sources](plugins/framecore-open-assets/skills/open-assets/references/reference-sources.md).

## Repository layout

| Path | Purpose |
| --- | --- |
| `plugins/framecore-open-assets/` | Complete installable plugin, independent of any sibling project |
| `.claude-plugin/marketplace.json` | This repository's single-plugin catalogue |
| `tools/check.py` | Source, metadata, reference and archive validation plus existing tests |
| `tools/package.py` | Deterministic single-plugin ZIP builder |
| `provenance/` | Immutable import receipt and SHA-256 file inventory |
| `.github/workflows/ci.yml` | Offline test and packaging checks on Ubuntu/Python 3.12 |

The nested plugin directory preserves the established packaging contract. It is not a submodule and does not fetch Creative Studio. The imported plugin's historical documentation and repository URL still identify its original home; the root documentation here describes this standalone repository. Future plugin releases can update those fields with a coordinated version bump.

## Validate and package

```bash
python3 -m pip install -r requirements-dev.txt
python3 tools/check.py
python3 tools/package.py
```

The ZIP in `dist/` contains one plugin at the archive root, including its hidden compatibility manifests. It excludes the marketplace, CI, Git history and development output. CI uses the same local check. Live provider requests are intentionally separate from automated tests.

## Licence

Original FrameCore Works code: [Apache-2.0](LICENSE). See [NOTICE](NOTICE). Provider data and media retain their own rights; the code licence does not relicense downloaded assets.
