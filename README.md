<div align="center">

# 🎨 Imagen PSD

**Rebuild a flat poster or infographic into an editable, layered PSD — live, layer by layer, inside a visible PhotoCraft window.**

[![English](https://img.shields.io/badge/README-English-orange?style=for-the-badge)](README.md)
[![简体中文](https://img.shields.io/badge/README-简体中文-blue?style=for-the-badge)](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![PhotoCraft MCP](https://img.shields.io/badge/Engine-PhotoCraft%20Local%20MCP-f97316?style=flat-square)](https://github.com/storytold/photocraft)
[![Platform](https://img.shields.io/badge/Platform-macOS%20(Verified)%20%7C%20Windows%20(WIP)-0ea5e9?style=flat-square)](#platform-support--auto-environment-check)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776ab?style=flat-square)](#quick-start)

<br />

<img src="docs/images/hero-showcase.png" alt="Imagen PSD Before and After Showcase" width="100%" />

</div>

---

## ✨ What Is Imagen PSD?

**Imagen PSD** is an AI Agent Skill + cross-platform MCP workflow (evolved from `imagen-codex-psd`) that turns a single flat image (`PNG`, `JPEG`, or `WebP`) into a **clean, editable layered `.psd` and `.pcraft` project**.

Instead of silently stitching a black-box PSD in the background, the AI connects to a **visible local PhotoCraft window via MCP** and rebuilds the artwork **from bottom to top**:

> **Clean Background** → **Card Panels & Native Vector Shapes** → **Split Transparent Objects & Icons** → **Native Editable Text Layers**

You can watch each layer appear on the real canvas, verify occlusion and typography in real time, and still keep working on other apps without losing window focus (`focus: false`).

---

## 💡 Why PhotoCraft Instead of Photoshop?

A key design difference of **Imagen PSD** is that final layered PSD construction runs through **[PhotoCraft](https://github.com/storytold/photocraft)** rather than Adobe Photoshop:

| Comparison | Adobe Photoshop + MCP | PhotoCraft Local MCP (**Imagen PSD**) |
| :--- | :--- | :--- |
| **License / Cost** | Requires a **paid genuine Adobe subscription** to use official UXP / MCP plugin channels | **100% open-source & free** (MIT / Apache-2.0); zero subscription barrier |
| **MCP Bridge Setup** | Restricted by commercial plugin ecosystem & licensing rules | **Self-hostable local MCP bridge** out of the box via `--control` + `photocraft-cli mcp --bridge` |
| **Custom Extensions** | Closed-source host; cannot patch bridge capabilities | Open-source host; supports **custom local bridge patches** (optional v0.23.1 scoped `doc_place` patch included) |
| **Security Boundary** | Broad desktop plugin privileges | Loopback `127.0.0.1` only, ephemeral private token (`0700` / Windows User ACL), strictly scoped read/write directories |
| **Editable PSD Output** | Native `.psd` | Exports layered `.psd` & `.pcraft` with **native editable text, shapes, smart objects & masks** |

> **In short:** Photoshop MCP requires a paid licensed installation and locked plugin plumbing. PhotoCraft removes that paywall and lets anyone **self-host and customize a local MCP bridge** while still delivering genuine layered `.psd` files.

---

## 🖼️ Real Showcase (Captured Live in PhotoCraft)

Both real-world infographics below (`1672 × 941 px`) were reconstructed layer-by-layer in a visible PhotoCraft window, saved as `.psd`, reopened to verify layer stacks, and round-trip text-edit tested on verification copies.

### Case 1 · Policy to Accessible Driving (`97 Editable Layers`)
> **60 Native Text Layers** · **31 Vector Shape Layers** · **5 Smart Objects** · **1 Pixel Background**

<p align="center">
  <img src="docs/images/photocraft-layers-policy.png" alt="PhotoCraft 97-layer editable PSD screenshot" width="100%" />
</p>

### Case 2 · Accessible Modification Pain Points (`90 Editable Layers`)
> **48 Native Text Layers** · **34 Vector Shape Layers** · **7 Smart Objects** · **1 Pixel Background**

<p align="center">
  <img src="docs/images/photocraft-layers-painpoints.png" alt="PhotoCraft 90-layer editable PSD screenshot" width="100%" />
</p>

---

## 🏗️ End-to-End Architecture

<p align="center">
  <img src="docs/images/workflow-architecture-en.png" alt="Imagen PSD Workflow Architecture (English)" width="100%" />
</p>

1. **Cross-Platform Env Check (`photocraft_setup.py`)** — Detects OS, CPU architecture, Python/Pillow dependencies, PhotoCraft desktop app + matching CLI version, and bridge flags before touching any canvas.
2. **Full-Canvas Scene & Layer Planning** — Scans edges, corners, and occlusions; separates pure background decorations from editable cards, shapes, icons, and native text; offers font candidate comparison sheets when the original font is uncertain.
3. **Sparse Asset Sheet Generation & Alpha Splitting (`split_sheet.py`)** — Packs compatible foreground elements onto sparse transparent sheets to reduce generation calls, then crops each element via verified explicit bounding boxes without chopping fine strokes or shadows. *(Note: image generation during decomposition has only been tested with **Codex image generation** so far; other image models remain untested.)*
4. **Visible Layer-by-Layer Assembly via Local MCP** — Launches an isolated controlled PhotoCraft window bound to `127.0.0.1` with a private token and scoped directories, building layers bottom-up with non-intrusive `focus: false` visual inspection.
5. **Reopen & Edit-Text Verification** — Saves `.psd` and `.pcraft`, reopens to verify layer hierarchy and alignment, and tests live text editing + save + reopen on a copy before reporting honest fidelity notes.

---

## 💻 Platform Support & Auto Environment Check

> **Current Compatibility Notice:**
> - **Operating System:** Currently verified on **macOS (Apple Silicon)** only. Windows detection and permission handling are implemented and unit-tested, but real-device Windows validation is still pending.
> - **Image Generation Model:** Foreground/background decomposition and asset sheet generation have currently been tested **only with Codex built-in image generation**. Other image generation models/APIs are untested and may behave differently.

To simplify onboarding across machines, the Skill bundles a cross-platform environment check & bootstrap script (`skills/imagen-psd/scripts/photocraft_setup.py`) that detects missing dependencies, auto-installs Python packages (`Pillow`) when `--install-deps` is passed, and guides platform-specific PhotoCraft installation.

### What You Need by OS

| Component | macOS (Apple Silicon / Intel) | Windows (x64 / ARM64 · Experimental) | Handled by Auto-Check? |
| :--- | :--- | :--- | :--- |
| **Python 3.9+** | `brew install python` or [python.org](https://www.python.org/downloads/) | `winget install Python.Python.3.12` or [python.org](https://www.python.org/downloads/) | ✅ Detects version & reports if `< 3.9` |
| **Pillow (`PIL`)** | Required by `split_sheet.py` for alpha asset splitting | Required by `split_sheet.py` for alpha asset splitting | ✅ Auto-detected & **auto-installed** via `check --install-deps` |
| **PhotoCraft App + CLI** | Download matching arch from [PhotoCraft Releases](https://github.com/storytold/photocraft/releases/latest) (`/Applications/PhotoCraft.app`) | Download matching arch installer/portable + matching `photocraft-cli.exe` from [PhotoCraft Releases](https://github.com/storytold/photocraft/releases/latest) | ✅ Auto-discovers app & CLI, verifies matching version & bridge flags, guides install if missing |
| **AI Host & Image Gen** | Skill- & stdio MCP-capable host (tested with **Codex built-in image generation**; other image models pending testing) | Same as macOS | ✅ Outputs ready-to-wire stdio MCP `command` & `args` |
| **Optional Bridge Patch** | Rust toolchain (`cargo`) only if self-building `v0.23.1` with scoped `doc_place` | Experimental (not hardware-verified yet) | Optional — official app works with visible copy/paste fallback |

### Skill Layout & Sample Auto-Check Output

<p align="center">
  <img src="docs/images/env-check-demo-en.png" alt="Skill structure and cross-platform setup check output (English)" width="100%" />
</p>

> **Safety Boundary:** `photocraft_setup.py` can auto-install missing Python packages (`Pillow`) when invoked with `--install-deps`, and will detect & guide installation for PhotoCraft desktop binaries from official releases. It **never** downloads untrusted executables silently, **never** bypasses OS code-signing, and **never** overwrites your global MCP config without confirmation.

---

## 🚀 Quick Start

### 1. Clone & Install the Skill

```bash
git clone https://github.com/weiweidounai0131/imagen-psd.git
cd imagen-psd

# Copy the complete skill directory (keep scripts/ and references/ intact)
mkdir -p ~/.codex/skills
cp -R skills/imagen-psd ~/.codex/skills/imagen-psd
```

> On Windows (PowerShell):
> ```powershell
> New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
> Copy-Item -Recurse -Force "skills\imagen-psd" "$HOME\.codex\skills\imagen-psd"
> ```
> Restart or reload your AI host client so it discovers `imagen-psd`.

### 2. Run Environment Check (with Auto Dependency Install)

```bash
# macOS
python3 ~/.codex/skills/imagen-psd/scripts/photocraft_setup.py check --install-deps

# Windows (PowerShell)
py -3 "$HOME\.codex\skills\imagen-psd\scripts\photocraft_setup.py" check --install-deps
```

- If `status` is `"available"` → You are ready to launch a controlled visible PhotoCraft session.
- If `status` is `"missing"` or `"version_mismatch"` → Follow the returned `install_url` to install the matching PhotoCraft desktop app and CLI for your OS/architecture, then re-run `check`.

### 3. Start a Controlled Visible MCP Session & Use in Chat

```bash
# macOS example
python3 ~/.codex/skills/imagen-psd/scripts/photocraft_setup.py start \
  --read-root /path/to/your/assets \
  --write-root /path/to/your/output
```

Then ask your AI assistant:

> **Use `imagen-psd` to rebuild this image into an editable layered PSD inside a visible PhotoCraft window.**

---

## ⚙️ Advanced Configuration & Optional Patch

<details>
<summary><b>Custom PhotoCraft Paths (Non-Default Install / Custom Build)</b></summary>

If PhotoCraft is installed outside default locations, pass explicit overrides (priority: CLI flags → env vars → user config → auto-discovery):

```bash
python3 skills/imagen-psd/scripts/photocraft_setup.py \
  --app "/path/to/PhotoCraft" \
  --cli "/path/to/photocraft-cli" \
  check
```

Or save a local user config file (never commit personal paths or tokens to Git):
- **macOS:** `~/Library/Application Support/imagen-psd/config.json` *(also backward-compatible with `photocraft-layered-rebuild/config.json`)*
- **Windows:** `%APPDATA%\imagen-psd\config.json`

```json
{
  "app": "/path/to/PhotoCraft",
  "cli": "/path/to/photocraft-cli"
}
```

</details>

<details>
<summary><b>Optional Source Bridge Patch (PhotoCraft v0.23.1 Scoped <code>doc_place</code>)</b></summary>

Some official PhotoCraft builds restrict direct file placement over the MCP bridge. This repository includes an **optional, auditable source patch** at [`third_party/photocraft-v0.23.1-bridge.patch`](third_party/photocraft-v0.23.1-bridge.patch) targeting upstream commit `45066c48292e92229ada3459a83453439514c83d` (`v0.23.1`).

- Adds read-root-restricted `app.place` so `doc_place` can place transparent smart objects directly into the active document while rejecting paths outside `--automation-read-root`.
- Does **not** overwrite the official PhotoCraft app; build and keep it in an isolated folder.
- Full build & i18n instructions are documented in [`third_party/README.md`](third_party/README.md).
- If you prefer not to compile, the Skill supports a verified visible-window copy/paste fallback on official builds.

</details>

<details>
<summary><b>Run Automated Unit Tests</b></summary>

```bash
# macOS / Linux
python3 -m unittest discover -s tests -v

# Windows
py -3 -m unittest discover -s tests -v
```

Covers candidate discovery on macOS/Windows, version-mismatch guards, Windows user ACL isolation, legacy config fallback, missing Pillow detection, and `--install-deps` invocation.

</details>

---

## 📋 Verification Matrix & Honest Limitations

We clearly distinguish what has been verified on real hardware from what has only been unit-tested:

| Environment / Scenario | Status | Notes |
| :--- | :---: | :--- |
| **macOS Apple Silicon + PhotoCraft 0.23.1** | ✅ Verified | Controlled window launch, MCP handshake, `ui_inspect`, bottom-up layer rebuild, `.psd` save/reopen, and text edit round-trip verified on real cases. |
| **Codex Image Generation** | ✅ Verified | Asset sheet and clean background generation have been verified with Codex built-in image generation. |
| **Other Image Generation Models** | ⏳ Pending Testing | Third-party or alternative image generation models/APIs have not been tested yet. |
| **Windows (x64 / ARM64)** | 🧪 Simulated Only | Path discovery, `--new-instance`, and `icacls` user-only ACL logic pass unit tests; **real Windows end-to-end verification is still needed** before claiming full Windows parity. |
| **Adobe Photoshop Round-Trip** | ⚠️ Not Tested | PSDs reopen cleanly in PhotoCraft; full visual/font parity inside Adobe Photoshop has not been exhaustively tested. |
| **Auto-Linked Text & Badges** | ℹ️ Independent | Text layers and backing shapes/pills are independently editable unless explicitly verified as auto-linked by the host editor. |

---

## 📄 License & Credits

- Project files are licensed under the **[MIT License](LICENSE)**.
- Optional PhotoCraft bridge patch in [`third_party/`](third_party/) follows upstream **[PhotoCraft](https://github.com/storytold/photocraft)** MIT licensing ([`third_party/photocraft-LICENSE-MIT`](third_party/photocraft-LICENSE-MIT)), copyright ArtCraft Team and contributors. PhotoCraft is a trademark/name of its respective owners; this repository is an independent community project.
- This repository ships **no** PhotoCraft binaries, private tokens, personal configs, copyrighted fonts, or user PSD files.
