# Install FrameCore Open Assets

This is the complete installation procedure for the assistant performing a user-requested installation. Open Assets is one plugin with one skill, `open-assets`. Creative Studio, FrameMotion, FrameCut and Toolbox are optional; Open Assets never requires or calls them.

## Paste this prompt

Paste the repository link into the assistant with one sentence, in any language. The same sentence works in Claude Code, Codex and ChatGPT:

```text
Install FrameCore Open Assets for me from
https://github.com/FrameCoreWorks/framecore-open-assets
Read its installation guide for this app first, then explain each step in plain words.
```

The request is the installation consent. The assistant follows the section for its host below, says in one plain sentence what each step does, shows no command unless asked, and afterwards runs [the first check](#the-first-check). Look for an existing installation first and update it instead of creating a second copy.

## Requirements

- Python 3.10 or newer and a shell or code execution tool.
- Pillow for images and texture packages; FFmpeg and FFprobe for audio and video. Install missing ones only with the user's yes.
- Network access to the sources. In a cloud container follow [Running Open Assets in a cloud container](docs/CLOUD_NETWORK.md).

## The first check

Run `runtime.py status --brief` from the installed plugin (it makes no network request) and tell the user in one sentence what works here. In a cloud session also run `runtime.py reach`, which shows the sources this environment lets through and the addresses to allow for the rest. Then offer one example search.

## Claude Code

Run inside Claude Code:

```text
/plugin marketplace add FrameCoreWorks/framecore-open-assets
/plugin install framecore-open-assets@framecore-open-assets
```

The marketplace name is `framecore-open-assets`; it contains exactly one plugin with the same technical name. Creative Studio's marketplace carries the same plugin as `framecore-open-assets@framecore-works`; install it from one marketplace only. If both copies are installed, both stay enabled (observed with Claude Code 2.1.316 on 2026-10-31 for Toolbox), so remove one with `claude plugin uninstall framecore-open-assets@framecore-open-assets`.

After installation, resolve its installed runtime and run `status`. Use `--host claude_code` for actual Claude Code execution. The official [marketplace documentation](https://code.claude.com/docs/en/plugin-marketplaces) describes repository and local-path installation.

## Claude apps

With Creative Studio, turn on **FrameCore Open Assets** in Studio's marketplace (`FrameCoreWorks/framecore-works-creative-studio`); the apps do not install companion plugins by themselves. Without Studio: **Customize > Plugins > Add > Add marketplace**, enter `FrameCoreWorks/framecore-open-assets` and turn on **FrameCore Open Assets**. Use one marketplace, not both, or the plugin appears twice. Account policy and available code/network tools determine whether the runtime can execute. Use `--host claude_apps` only for execution in a Claude app. This repository does not claim that an app installation or runtime was tested.

## Codex

Check the user's ChatGPT Work account, enabled plugins and native skills first. Account copies can be absent from `codex plugin list`. Keep one route per plugin. If a copy exists, update it through its current route. Inspect local edits and get the user's approval before removing a duplicate.

Where Codex has its own plugin manager (`codex plugin marketplace --help` prints its commands; Codex CLI 0.166.0, checked 2026-10-31), install from Creative Studio's marketplace, which pins this plugin:

```sh
codex plugin marketplace add FrameCoreWorks/framecore-works-creative-studio
codex plugin add framecore-open-assets@framecore-works
```

Codex then lists the skill as `framecore-open-assets:open-assets`; update with `codex plugin marketplace upgrade framecore-works` and the same `codex plugin add`. Never also create the native entry below for the same user: both would load. Otherwise use the host's native plugin installation/discovery flow with the complete `plugins/framecore-open-assets` directory or its generated archive, when that host offers one. Keep `plugin.json`, `.codex-plugin/plugin.json`, the skill, scripts, provider registry and references together. Do not install only `SKILL.md` into personal skills: its relative runtime would be missing.

### Native entry with the complete bundle

Without a native plugin installer, use the same direct-source pattern as Creative Studio and Toolbox. Python 3.10+ is sufficient. On the user's installation request, resolve the actual Codex skill scope (`.agents/skills` for the selected project or `~/.agents/skills` for the user) and a persistent bundle location outside every skill-discovery root. Inspect active scopes for an existing `open-assets` skill or plugin first and preserve existing or edited content. From a checkout at a verified full commit, the assistant substitutes absolute paths:

```sh
python3 tools/install_codex.py plan --skills-dir "<skills-dir>" --bundle-dir "<bundle-dir>" --source-commit "<40-character-commit>"
python3 tools/install_codex.py install --skills-dir "<skills-dir>" --bundle-dir "<bundle-dir>" --source-commit "<40-character-commit>"
python3 tools/install_codex.py verify --skills-dir "<skills-dir>" --bundle-dir "<bundle-dir>" --source-commit "<40-character-commit>"
```

The helper makes no network requests. It copies the complete plugin into the bundle, creates one native `open-assets` entry pointing to the bundled skill, and records file hashes and the source commit in `installation.json`. `plan` writes nothing; identical repeats are read-only; conflicting, edited or partial installations are rejected and left untouched. A receipt proves file installation, not host activation: refresh the Codex skills view or start a new session. To update, choose a new versioned bundle path and replace only the verified previous entry under the user's update request.

After installation, run `python3 "<bundle-dir>/scripts/runtime.py" status --host codex` (only when actually running in Codex; plain `status` reports every host). Direct CLI use also works in a local checkout with the requirements above.

## ChatGPT

<a id="chatgpt-work"></a>

ChatGPT saves plugins only through OpenAI's own **Plugin Creator**, which a new user often does not have yet. Install it once: side menu > **Plugins** (Wtyczki) > **Search plugins** (Wyszukaj wtyczki) > `Plugin Creator` > the one by **OpenAI** (not look-alikes such as "Plugin Creator Plus") > **+** or **Install**. Then, in a new conversation in Work mode, type `@`, select **Plugin Creator** from the menu and paste the request. An assistant without Plugin Creator's create and update tools in the conversation saves nothing and gives the user these steps instead.

### Update without a ZIP

This is the route for a first installation and for an update. Never ask the user to download, attach or upload a ZIP. `create_plugin` and `update_plugin` take only `archive`, a path to a ZIP in code execution, and code execution there has no network; the GitHub connector returns file text to the model but writes no file. A failed download in code execution is therefore expected and no reason to stop: copy the files' text from the connector into code cells, check them against the git blob hashes and zip them there. A saved manifest that carries private host settings is merged: change only the keys that differ between OLD and NEW (usually `version`) and check it by its `version`.

1. Resolve `main` to one full commit. List `plugins/framecore-open-assets/` recursively at that commit through the connector; each
   entry carries its git blob `sha` and `size` (NEW). Search Plugin Creator's saved plugins for FrameCore Open
   Assets: none means a first installation; otherwise this is an update of that identity (list the commit that released the saved
   version, the commit named "Open Assets <version>" in the history, as OLD).
2. Choose the files: a first installation takes every file; an update takes every path whose NEW hash differs from
   OLD or that is new, deletes the paths in OLD but not in NEW, and merges any private edit by hand.
   The plugin's `tests/` folder is not needed at run time and may be left out.
3. Read each chosen file through the connector and write its exact text in code execution under
   `/mnt/data/open-assets/<path>` (`pathlib.Path(...).write_text(text, encoding='utf-8')`; for a long file several
   cells that append in order). Keep every character, including the final newline. Write
   `/mnt/data/expect.json` as {path: git blob sha} for the chosen files, copied from NEW.
4. Check and zip in one cell; it writes the ZIP only when every file matches:

   ```python
   import hashlib,json,pathlib,zipfile
   R=pathlib.Path('/mnt/data/open-assets');E=json.load(open('/mnt/data/expect.json'))
   bad=[p for p,h in E.items() if not (R/p).is_file() or hashlib.sha1(b'blob %d\0'%len(d:=(R/p).read_bytes())+d).hexdigest()!=h]
   print('BAD',bad) if bad else print('OK',len(E))
   if not bad:
       with zipfile.ZipFile('/mnt/data/open-assets.zip','w',zipfile.ZIP_DEFLATED) as z:[z.write(R/p,p) for p in sorted(E)]
   ```

   For each path in `BAD`, read the file again from the connector and rewrite it unchanged; never patch it by guess.
5. First installation: `create_plugin(archive="/mnt/data/open-assets.zip")`. Update: `update_plugin` with the same
   archive, the delete paths and the current release guard; an update overlays the saved release, so a ZIP of only
   the changed files is enough. Read back the saved manifests and skill, and report save and checks separately.

Where code execution can read the whole repository (a host with network), `tools/package.py`, or `tools/hosted_update.py plan` and `pack`, build the same archive directly.

After the save, resolve the installed `open-assets` skill in the actual host and run [the first check](#the-first-check). Ordinary ChatGPT without code execution can plan a search but cannot run it.

## Direct CLI use

From the repository root:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py status
```

For a real sourcing task, replace the placeholders with the executing host, actual model identifier and writable paths **outside the repository**:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py \
  --state /absolute/project/open-assets-state \
  search --host ACTUAL_HOST --model ACTUAL_MODEL \
  --provider met --category graphics --query sunflowers --limit 3 \
  --out /absolute/project/assets/search.json
```

Review the chosen source, licence, creator, variant and warnings. The first selected asset for a host/provider/category uses `verify`, which both downloads it and writes a provenance sidecar:

```bash
python3 plugins/framecore-open-assets/scripts/runtime.py \
  --state /absolute/project/open-assets-state \
  verify --host ACTUAL_HOST --model ACTUAL_MODEL \
  --results /absolute/project/assets/search.json --index 0 --variant 0 \
  --out /absolute/project/assets/sunflowers.jpg
```

Do not repeat a successful `verify` as a second download. Consult the [skill](plugins/framecore-open-assets/skills/open-assets/SKILL.md) and [contract](plugins/framecore-open-assets/skills/open-assets/references/contract.md) for rights review, expiry, limits and failures.
