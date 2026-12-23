# Provider index

Only qualified providers with an observed live search/download/decode are packaged (Work for the first fourteen; Claude Code for the later additions, Work NOT_RUN). Read the selected official-source dossier before calling its module. Provider qualification, asset rights and current-host readiness are separate.

| Provider | Categories | Details |
| --- | --- | --- |
| Wikimedia Commons | photos, graphics, audio, music, sfx, video | [commons](providers/commons.md) |
| The Metropolitan Museum of Art | graphics, photos | [met](providers/met.md) |
| Cleveland Museum of Art | graphics, photos | [cleveland](providers/cleveland.md) |
| Rijksmuseum | graphics | [rijks](providers/rijks.md) |
| Library of Congress (LoC) | photos | [loc](providers/loc.md) |
| NASA Image and Video Library | photos, video, audio | [nasa](providers/nasa.md) |
| LibriVox | audio | [librivox](providers/librivox.md) |
| Finna (National Library of Finland) | photos | [finna](providers/finna.md) |
| Wellcome Collection | photos, graphics | [wellcome](providers/wellcome.md) |
| ambientCG | graphics | [ambientcg](providers/ambientcg.md) |
| PhyloPic | graphics | [phylopic](providers/phylopic.md) |
| Poly Haven | graphics | [polyhaven](providers/polyhaven.md) |
| SMK (National Gallery of Denmark) | graphics | [smk](providers/smk.md) |
| SFXMint (discovered through GitHub mapping) | sfx | [sfxmint](providers/sfxmint.md) |
| Incompetech (Kevin MacLeod) | music | [incompetech](providers/incompetech.md) |
| Internet Archive (whitelisted collections) | music, sfx, audio, video | [archive](providers/archive.md) |
| Library of Congress: National Jukebox (before 1923) | music | [jukebox](providers/jukebox.md) |
| NASA Scientific Visualization Studio (on hold since 2026-12-22) | photos, video | [nasasvs](providers/nasasvs.md) |
| Meta Open Sound: Oculus Audio Pack 1 | sfx | [metasound](providers/metasound.md) |
| UI SFX (CC0 interface sounds) | sfx | [uisfx](providers/uisfx.md) |
| Kenney audio packs (CC0, GitHub mirrors) | sfx | [kenney](providers/kenney.md) |
| SFX Kit (Wyzowl, CC0 video sound effects) | sfx | [sfxkit](providers/sfxkit.md) |
| Adbertiser SFX (CC0 sound effects for reels) | sfx | [adbertiser](providers/adbertiser.md) |
| Button Sounds (MIT recorded clicks and toggles) | sfx | [buttonsounds](providers/buttonsounds.md) |
| USC sound-effect libraries (CC0, Internet Archive) | sfx, audio | [usc](providers/usc.md) |
| US National Park Service sound libraries (public domain) | sfx, audio | [nps](providers/nps.md) |
| VCSL instrument samples (CC0) | sfx, audio | [vcsl](providers/vcsl.md) |
| VSCO 2 CE orchestra samples (CC0) | sfx, audio | [vsco](providers/vsco.md) |
| KayKit low-poly 3D kits (CC0) | models | [kaykit](providers/kaykit.md) |
| Polygonal Mind 3D props (CC0) | models | [polygonalmind](providers/polygonalmind.md) |
| Iconify (open-source icon sets) | icons | [iconify](providers/iconify.md) |
| Fontsource (open-source web fonts) | fonts | [fontsource](providers/fontsource.md) |

Thirty-one active providers and one on hold. LoC is limited to two collections given to the public domain by their photographers: Gottlieb (jazz portraits, 1938 to 1948) and Highsmith (tens of thousands of modern, mostly colour photographs of the United States); Rijksmuseum to explicit PDM/CC0 image records. NASA supplies photos/video. Incompetech adds one composer's CC BY catalogue with BPM and mood; broader music and recorded SFX remain gaps. 0.7.0 adds the Internet Archive (only reviewed collections; uploader-declared licences), the National Jukebox (US-only, review gate), NASA SVS (review gate), Meta Open Sound (CC BY 4.0, fixed credit) and UI SFX (CC0). 0.8.0 adds Iconify (category icons) and Fontsource (category fonts). 0.9.0 adds Kenney's CC0 audio packs (467 short game SFX: impacts, glitches, UI, sci-fi, foley) through pinned GitHub mirrors, SFX Kit (320 CC0 video SFX with sync points) and Adbertiser SFX (408 CC0 reel SFX): whooshes, risers, cinematic hits, typing and glitches are now covered. 0.11.0 adds the USC vintage effect libraries, the National Park Service sound libraries and VCSL instrument samples, and puts NASA SVS on hold. 0.12.0 adds the Carol M. Highsmith Archive to the Library of Congress adapter. 0.15.0 adds 3D models (category models: KayKit and Polygonal Mind) and VSCO 2 CE orchestra samples. 0.13.0 adds no source; Openverse was checked and left out (its robots.txt disallows AI agents and its image API, and anonymous use ends at ten searches a day). OpenGameArt was checked and left out: its robots.txt disallows Claude and other AI agents on the whole site.

Work search/download evidence is dated 2026-10-28; installed-client behavior in Codex/Claude remains NOT_RUN. Every new host/category still verifies its first actual file. A successful sample cannot guarantee future availability or every catalogue item.

Pinterest is not a provider: it is a reference-only source used through an optional separate connector. See [reference sources](reference-sources.md).
