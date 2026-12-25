# FrameCore Open Assets

Free media for your projects in **Claude, Codex and ChatGPT**, maintained by FrameCore Works. Say what you need, for example "old paper texture in 4K" or "calm music for a 30 s reel": Open Assets searches museums, archives and open libraries, shows you what it found, checks the licence, and saves the file you choose together with the author's credit. No accounts and no API keys.

**Current plugin version: 0.15.4.** Open Assets is a complete standalone plugin. It also works as the asset companion of [FrameCore Works Creative Studio](https://github.com/FrameCoreWorks/framecore-works-creative-studio): Studio keeps the brief and the final review, Open Assets finds and saves the files, and FrameMotion, FrameCut and Toolbox use them with their source records through the shared `framecore-task-result/1` contract.

**Install:** paste this repository's link into your assistant and ask it to install Open Assets; see [Installation](INSTALL.md) for each host.

[![A numbered contact sheet with eight winter landscapes: a Japanese print, Dutch skating scenes, a snowy field, a red sunset, an etching and an engraving](assets/demo/contact-sheet.jpg)](assets/demo/README.md)

The answer to "winter landscape": pick the number printed on a picture, even if the numbers skip. The assistant checks the selected file and its licence before delivery ([the works and their credits](assets/demo/README.md)).

[![Eight low-poly 3D models: a yellow taxi, an armchair, a burger, a knight, a decorated christmas tree, a castle, a space truck and a palm tree](assets/demo/models-sheet.jpg)](assets/demo/README.md)

New in 0.15.0: about 1,800 free 3D models for Blender, three.js and games, drawn the same way before you choose.

## What you can ask for

| You need | Where it looks |
| --- | --- |
| Photos | Library of Congress (jazz portraits, modern photographs of the United States), NASA, Wikimedia Commons, Finna, museum object photos |
| Paintings, prints, illustrations | The Met, Rijksmuseum, Cleveland Museum of Art, SMK, Wellcome Collection, Wikimedia Commons |
| Textures, materials, 3D-ready surfaces | ambientCG, Poly Haven |
| 3D models (low-poly furniture, cars, buildings, nature, food, animated characters) | KayKit, Polygonal Mind |
| Silhouettes of animals and plants | PhyloPic |
| Sound effects | Kenney, SFX Kit, Adbertiser SFX, UI SFX, Button Sounds, Meta Open Sound, SFXMint, USC vintage Hollywood effects, US National Park Service nature recordings |
| Music | Incompetech (Kevin MacLeod), Internet Archive (reviewed collections), National Jukebox (recordings before 1923) |
| Instrument samples for building your own music | VSCO 2 CE (orchestra), VCSL (percussion, keyboards, folk instruments) |
| Speech and archive recordings | LibriVox, NASA, Internet Archive |
| Video | NASA, Wikimedia Commons, Internet Archive |
| Icons and fonts | Iconify, Fontsource |

That is 31 sources; the [provider index](plugins/framecore-open-assets/skills/open-assets/references/provider-index.md) describes each one and its rules. Not covered: modern stock video with people, photorealistic 3D scans, colour LUTs and film-grain overlays.

## What you get with every file

- **A checked licence.** Unknown, non-commercial or unsupported rights are blocked. Some files need a decision from you, such as share-alike terms or a recognizable person, and the assistant asks.
- **A credit record.** A small file next to the asset names the source, creator, licence, the credit line to use and the file's fingerprint.
- **A working file.** Images, sounds, videos and 3D models are opened and measured before the assistant says they are ready.

A licence check is not legal advice: trademarks, privacy and music claims (Content ID) can still apply, and the assistant says so where it matters.

## What it needs

An assistant that can run code, Python 3.10+, and a network that lets it reach the sources. Pillow checks images; FFmpeg checks sound and video. Your own files are never uploaded. Without code execution it can only plan the search.

Working in the cloud (Claude Code on the web or phone)? Media sites are often blocked there. Ask "check which sources you can reach"; the assistant then lists the addresses to allow.

### If search fails

A search can return no matches even when a source is reachable. The included KayKit and Polygonal Mind indexes can suggest model names offline. Checking or saving a model still needs a connection. Ask the assistant to run the connection check, or run it yourself:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py reach
```

- Overall `blocked` means none of the tested sources was ready. Check each source below it. If access is explicitly refused, check the relevant domains with the person who manages the [network settings](docs/CLOUD_NETWORK.md). The full allowlist includes other providers too.
- `reachable`: the address answers, but a search can still be refused with HTTP 401, 403 or 429 or a CAPTCHA page. Some sources refuse cloud addresses and work from a home connection. The assistant uses another source, and asks first when you named the source yourself.
- `unreachable` or `unknown` for one source: it may be down, or a local DNS or proxy problem is in the way. Check which other sources are listed as ready.

`reach` only opens a connection; it sends no request to the site.

## Pinterest is for inspiration only

Pinterest is not one of the sources above, and nothing from it is cleared for finished work. With the optional Toolbox entry `pinterest-references` the assistant can collect pins for a moodboard and keeps them apart from licensed files ([reference sources](plugins/framecore-open-assets/skills/open-assets/references/reference-sources.md)).

## Start here

- [Installation](INSTALL.md) for Claude Code, the Claude apps, Codex and ChatGPT
- [The skill](plugins/framecore-open-assets/skills/open-assets/SKILL.md) and the [commands and output contract](plugins/framecore-open-assets/skills/open-assets/references/contract.md)
- [Plugin changelog](plugins/framecore-open-assets/CHANGELOG.md)
- [Development rules](AGENTS.md), [contributing](CONTRIBUTING.md), the latest [handover](docs/handover-2026-12-23.md) and [validation records](docs/VALIDATION.md)

## Licence

Code: [Apache-2.0](LICENSE), see [NOTICE](NOTICE). The media you download keeps its own licence; the code licence does not change it.
