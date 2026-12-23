# FrameCore Open Assets

Free photos, art, textures, 3D models, icons, fonts, music, sound effects and video for Claude, Codex and ChatGPT,
with the licence checked and the credit saved next to every file. It works on its own; Creative Studio,
FrameMotion, FrameCut and Toolbox (Earshot) read its source records when they are installed.

Search official free APIs without signup or keys, inspect each asset's rights, and save a decoded
file with source, creator, licence, attribution, hash and verification evidence. Public provider
requests leave the executing host; no client media is uploaded. There is no remote MCP server,
paid generation, account setup or browser scraping.

## Provider coverage

31 active sources in eleven kinds of media; the [provider index](skills/open-assets/references/provider-index.md)
lists each one with its own module and rights rules. NASA, LibriVox and the National Jukebox need a review of
the chosen item and use; share-alike needs deliberate acceptance. Modern stock video with people, colour LUTs
and film-grain overlays remain gaps.

## Installation and capabilities

Use the complete host procedure in the [installation guide](https://github.com/FrameCoreWorks/framecore-open-assets/blob/main/INSTALL.md)
(Claude, Codex and ChatGPT). The plugin itself uses Python's standard
library. Image verification also needs Pillow; audio/video verification needs FFmpeg and FFprobe.
Ask before installing missing dependencies. No model downloads are needed.

In Claude Code 2.1.275 or later, one line adds the marketplace and installs the plugin:

```text
/plugin install framecore-open-assets --marketplace FrameCoreWorks/framecore-open-assets
```

The skill is readable in compatible clients; execution requires a shell/code tool and permitted
network. An ordinary chat without those capabilities can plan but cannot claim searches/downloads.
Provider verification is local to the actual host/category/runtime and expires after one day.
A test on one host proves nothing about another.

## Developer checks

Run the files in `tests/` with Python from this plugin directory; the repository's `tools/check.py` runs all of them. Tests cover observed API response shapes, rights gates,
provenance tampering, HTTP blocks/cache/budgets, actual image decoding and package discovery.
No test installs upstream software or makes a provider request. Live CLI tests need separate
authorization and are not part of these checks.

Callers that coordinate several plugins can read [capabilities.json](capabilities.json) and ask for a
`framecore-task-result/1` envelope with `--envelope-out`; the shared schema is in
[contracts/framecore-task.schema.json](contracts/framecore-task.schema.json).

Operational examples and complete input/output/error contracts are in the
[Open Assets skill](skills/open-assets/SKILL.md) and [runtime contract](skills/open-assets/references/contract.md).
Do not save downloaded media, runtime state or credentials inside this package or commit them.
