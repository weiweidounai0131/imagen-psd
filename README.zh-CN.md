<div align="center">

# 🎨 Imagen PSD

**把单张扁平图片在可见的 PhotoCraft 窗口中，从底向上逐层重建为真正可编辑的分层 PSD。**

[![English](https://img.shields.io/badge/README-English-orange?style=for-the-badge)](README.md)
[![简体中文](https://img.shields.io/badge/README-简体中文-blue?style=for-the-badge)](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![PhotoCraft MCP](https://img.shields.io/badge/核心引擎-PhotoCraft%20本地%20MCP-f97316?style=flat-square)](https://github.com/storytold/photocraft)
[![Platform](https://img.shields.io/badge/支持平台-macOS%20(已实测)%20%7C%20Windows%20(待测)-0ea5e9?style=flat-square)](#平台支持与环境自动检测)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776ab?style=flat-square)](#快速开始)

<br />

<img src="docs/images/hero-showcase.png" alt="Imagen PSD 原图与 PhotoCraft 可编辑分层 PSD 效果对比" width="100%" />

</div>

---

## ✨ 项目简介

**Imagen PSD**（由原 `imagen-codex-psd` 全面升级更名而来）是一套面向 AI Agent 的 **Skill + 跨平台本地 MCP 工作流**，可将单张扁平海报或信息图（`PNG` / `JPEG` / `WebP`）重建为结构清晰、图层可编辑的 **`.psd` 与 `.pcraft` 工程文件**。

与传统“后台脚本盲拼一个黑盒 PSD”不同，Imagen PSD 让 AI 通过本地 MCP 桥接直接操作**可见的 PhotoCraft 软件窗口**，严格按照真实遮挡关系**从底向上逐层构建**：

> **完整干净背景** → **卡片底板与原生矢量形状** → **独立透明素材与图标** → **原生可编辑文字图层**

你可以在软件窗口中亲眼看到每一个图层逐步生成、核对遮挡与排版，同时借助 `focus: false` 非抢焦机制，在你处理电脑上其他工作时也能顺畅推进。

---

## 💡 为什么后端 PSD 生成使用 PhotoCraft，而不是 Photoshop？

这是 **Imagen PSD** 与其他 PSD 生成方案最核心的不同点：

| 对比维度 | Adobe Photoshop + MCP | PhotoCraft 本地 MCP（**Imagen PSD**） |
| :--- | :--- | :--- |
| **正版与订阅门槛** | 接入 Photoshop MCP / UXP 插件通常需要**正版 Adobe Creative Cloud 订阅**，门槛高、授权受限 | **完全开源免费**（MIT / Apache-2.0），无需正版订阅即可使用 |
| **MCP 服务搭建** | 受商业插件生态和授权体系限制，难以自由定制桥接协议 | **支持自行搭建本地 MCP 桥接**：自带 `--control` 端口与 `photocraft-cli mcp --bridge`，本地开箱即建 |
| **能力可扩展性** | 闭源宿主，无法自行修补底层自动化接口 | 开源宿主，可按需编译扩展（仓库附带 `v0.23.1` 可选源码补丁，支持受目录隔离保护的 `doc_place` 直接置入） |
| **本地安全边界** | 插件权限边界相对宽泛 | 仅监听 `127.0.0.1`、私有临时令牌（macOS `0700` / Windows 用户 ACL）、读写目录最小授权隔离 |
| **PSD 可编辑性** | 原生 `.psd` | 原生输出分层 `.psd` 与 `.pcraft`，保留**可编辑文字层、矢量形状、智能对象与蒙版** |

> **一句话总结**：Photoshop 必须正版订阅才能稳定使用 MCP，而 **PhotoCraft 无需正版费用，并且可以完全自主搭建与定制本地 MCP 桥接**，同时原生交付真正可编辑的分层 PSD。

---

## 🖼️ 实拍效果展示（PhotoCraft 真实图层界面）

以下两组案例均为真实复杂信息图（`1672 × 941 px`），在可见的 PhotoCraft 窗口中逐层重建并导出为 `.psd`，均已重开校验图层结构并在验证副本中完成改字、保存与重开测试。

### 案例一：《从政策到无障碍驾车之路》（97 个可编辑图层）
> **60 个原生文字层** · **31 个矢量形状层** · **5 个智能对象** · **1 个像素背景**

<p align="center">
  <img src="docs/images/photocraft-layers-policy.png" alt="PhotoCraft 打开 97 层可编辑 PSD 实拍界面" width="100%" />
</p>

### 案例二：《无障碍改装痛点》（90 个可编辑图层）
> **48 个原生文字层** · **34 个矢量形状层** · **7 个智能对象** · **1 个像素背景**

<p align="center">
  <img src="docs/images/photocraft-layers-painpoints.png" alt="PhotoCraft 打开 90 层可编辑 PSD 实拍界面" width="100%" />
</p>

---

## 🏗️ 端到端工作流架构

<p align="center">
  <img src="docs/images/workflow-architecture-zh.png" alt="Imagen PSD 五阶段端到端工作流架构图（中文版）" width="100%" />
</p>

1. **跨平台环境自动检测（`photocraft_setup.py`）**：自动识别操作系统、CPU 架构、Python/Pillow 依赖、PhotoCraft 桌面程序与同版本 CLI，确认桥接参数兼容后再启动。
2. **整图逐区扫描与拆层规划**：重点排查四角、边缘与遮挡区域；区分可留背景的细碎装饰与必须独立拆分的底板、形状、图标和文字；原字体不确定时先出候选字形对比图。
3. **多素材稀疏合图与像素级拆图（`split_sheet.py`）**：将适配的前景元素合并生成在稀疏透明素材图上以减少生图次数，再通过人工审阅后的精确包围盒切分，完整保留细线、阴影与半透明边缘。*（提示：拆解与素材生成环节目前仅实测 **Codex 内置生图**，其他生图模型待测试。）*
4. **PhotoCraft 本地 MCP 逐层组装**：在 `127.0.0.1` 启动独立受控可见窗口，按“背景 → 底板/形状 → 主体/图标 → 原生文字”顺序逐层落位，每层停顿观察并采用 `focus: false` 避免反复抢占前台焦点。
5. **重开验收与如实交付**：保存 `.psd` 与 `.pcraft`，重开检查图层名称/顺序/坐标，并在验证副本中实际改字保存重开；如实汇报保真度、字体近似与未测边界。

---

## 💻 平台支持与环境自动检测

> **当前适用范围提示：**
> - **操作系统**：该项目目前仅在 **macOS（Apple Silicon）** 环境下完成实机验证；Windows 路径发现与权限隔离逻辑已完成单元测试，真机端到端体验尚待实测。
> - **生图模型**：图像拆解过程中的背景补全与前景合图生成，目前**仅实测过 Codex 生图**，其他生图模型与接口尚待测试。

为降低不同设备与系统下的配置门槛，项目内置了跨平台环境检测与启动脚本（`skills/imagen-psd/scripts/photocraft_setup.py`）：

- **自动检测缺失项**：扫描操作系统、芯片架构、Python 版本、`Pillow` 拆图依赖、PhotoCraft 桌面客户端及同版本 `photocraft-cli` 与桥接参数；
- **自动安装 / 精准引导**：缺少 `Pillow` 等 Python 依赖时，执行 `check --install-deps` 即可自动调用 `pip` 安装补齐；缺少 PhotoCraft 程序或版本不一致时，自动返回当前系统与架构对应的官方下载链接与安装步骤，就绪后一键拉起受控窗口并验证 `MCP initialize + ui_inspect`。

### 不同系统需要安装什么？

| 组件 | macOS（Apple Silicon / Intel · 已实测） | Windows（x64 / ARM64 · 待真机实测） | 环境检测脚本处理方式 |
| :--- | :--- | :--- | :--- |
| **Python 3.9+** | `brew install python` 或从 [python.org](https://www.python.org/downloads/) 安装 | `winget install Python.Python.3.12` 或从 [python.org](https://www.python.org/downloads/) 安装 | ✅ 自动检测版本，低于 3.9 时明确提示升级 |
| **Pillow (`PIL`)** | `split_sheet.py` 透明素材拆图必需 | `split_sheet.py` 透明素材拆图必需 | ✅ 自动检测，执行 `check --install-deps` **自动安装** |
| **PhotoCraft 客户端 + CLI** | 从 [PhotoCraft 官方发布页](https://github.com/storytold/photocraft/releases/latest) 安装对应架构应用（默认 `/Applications/PhotoCraft.app`）及同版本 CLI | 从 [PhotoCraft 官方发布页](https://github.com/storytold/photocraft/releases/latest) 安装对应架构安装版/便携版及同版本 `photocraft-cli.exe` | ✅ 自动搜索默认路径/环境变量/用户配置，校验双端版本一致与桥接参数；缺失时输出官方安装指引 |
| **AI 客户端与生图能力** | 支持本地 Skills 与 stdio MCP 的客户端（当前**仅实测 Codex 生图**，其他生图模型待测） | 同 macOS | ✅ 启动后输出可直接接入宿主的 stdio `command` 与 `args` |
| **可选源码桥接补丁** | 仅在需要自编译 `v0.23.1` 受控 `doc_place` 增强版时需要 Rust (`cargo`) | 实验性（尚未在真机验证构建） | 可选：官方原版可直接配合可见窗口复制粘贴方案使用 |

### Skill 目录结构与环境检测输出示意

<p align="center">
  <img src="docs/images/env-check-demo-zh.png" alt="Skill 目录结构与跨平台环境检测终端输出示意（中文版）" width="100%" />
</p>

> **安全边界说明**：脚本通过 `--install-deps` 可自动补齐 Python 依赖（`Pillow`），但**不会**从未知渠道静默下载可执行程序，**不会**绕过系统签名校验，也**不会**擅自改写用户的全局 MCP 配置。

---

## 🚀 快速开始

### 第一步：克隆仓库并安装 Skill

```bash
git clone https://github.com/weiweidounai0131/imagen-psd.git
cd imagen-psd

# 完整复制整个 skills/imagen-psd 目录（保留 scripts/ 与 references/）
mkdir -p ~/.codex/skills
cp -R skills/imagen-psd ~/.codex/skills/imagen-psd
```

> Windows（PowerShell）：
> ```powershell
> New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
> Copy-Item -Recurse -Force "skills\imagen-psd" "$HOME\.codex\skills\imagen-psd"
> ```
> 复制完成后重载或重启 AI 客户端，使其发现 `imagen-psd` 技能。

### 第二步：运行环境检测（缺 Python 依赖自动安装）

```bash
# macOS
python3 ~/.codex/skills/imagen-psd/scripts/photocraft_setup.py check --install-deps

# Windows (PowerShell)
py -3 "$HOME\.codex\skills\imagen-psd\scripts\photocraft_setup.py" check --install-deps
```

- 返回 `"status": "available"`：环境与 PhotoCraft 均已就绪！
- 返回 `"status": "missing"` 或 `"version_mismatch"`：根据输出的 `install_url` 安装与本机系统/架构匹配的 PhotoCraft 与同版本 CLI，然后再次运行 `check`。

### 第三步：启动受控可见窗口并在对话中使用

```bash
# 启动仅授权本次项目目录的受控可见 PhotoCraft 会话
python3 ~/.codex/skills/imagen-psd/scripts/photocraft_setup.py start \
  --read-root /你的素材目录 \
  --write-root /你的输出目录
```

随后在 AI 对话中附上一张图片并直接说明：

> **请使用 `imagen-psd` 在 PhotoCraft 可见窗口中将这张图片逐层重建为可编辑分层 PSD。**

---

## ⚙️ 进阶配置与可选补丁

<details>
<summary><b>自定义 PhotoCraft 路径（非默认目录或自编译版本）</b></summary>

支持通过命令行参数、环境变量（`PHOTOCRAFT_APP` / `PHOTOCRAFT_CLI`）或本机配置文件显式指定路径（优先级：命令行 > 环境变量 > 配置文件 > 自动查找）：

```bash
python3 skills/imagen-psd/scripts/photocraft_setup.py \
  --app "/绝对路径/PhotoCraft" \
  --cli "/绝对路径/photocraft-cli" \
  check
```

本机配置文件位置（请勿提交到公开仓库，也不要在里面存放任何 token）：
- **macOS**：`~/Library/Application Support/imagen-psd/config.json` *（自动兼容旧路径 `photocraft-layered-rebuild/config.json`）*
- **Windows**：`%APPDATA%\imagen-psd\config.json`

```json
{
  "app": "/绝对路径/PhotoCraft",
  "cli": "/绝对路径/photocraft-cli"
}
```

</details>

<details>
<summary><b>可选：PhotoCraft v0.23.1 受控素材置入源码补丁</b></summary>

部分官方发布版在桥接模式下会限制直接文件置入。本仓库在 [`third_party/photocraft-v0.23.1-bridge.patch`](third_party/photocraft-v0.23.1-bridge.patch) 提供了针对上游提交 `45066c48292e92229ada3459a83453439514c83d`（`v0.23.1`）的可选源码补丁：

- 为桌面桥接增加受 `--automation-read-root` 严格限制的 `app.place`，供配套 `doc_place` 直接置入独立智能对象，同时拒绝越权目录及 `..` 路径；
- 请将自编译产物保存在独立目录，**不要覆盖官方应用**；
- 详细编译命令与多语言包配置见 [`third_party/README.md`](third_party/README.md)。
- 若不想自行编译，直接使用官方版配合技能内置的“可见窗口复制粘贴回退方案”即可。

</details>

<details>
<summary><b>运行本地自动化测试</b></summary>

```bash
# macOS / Linux
python3 -m unittest discover -s tests -v

# Windows
py -3 -m unittest discover -s tests -v
```

测试覆盖 macOS/Windows 路径发现、版本不一致拦截、Windows 用户专属 `icacls` ACL 隔离、旧版配置兼容、Pillow 缺失检测以及 `--install-deps` 自动安装逻辑。

</details>

---

## 📋 已验证范围与诚实边界

| 场景 | 验证状态 | 说明 |
| :--- | :---: | :--- |
| **macOS Apple Silicon + PhotoCraft 0.23.1** | ✅ 已实机验证 | 官方版与独立修复版均实测受控窗口启动、MCP 初始化与 `ui_inspect`；修复版实测逐层重建、`.psd` 保存重开与验证副本改字。 |
| **Codex 生图** | ✅ 已实测 | 拆解过程中的背景补全与前景稀疏合图生成均已通过 Codex 生图实测。 |
| **其他生图模型** | ⏳ 待测试 | 其他第三方生图模型或接口尚未实测，透明底与保真效果有待验证。 |
| **Windows（x64 / ARM64）** | 🧪 模拟测试通过 | 路径发现、`--new-instance` 与 `icacls` 权限分支已通过单元测试；**尚未在真实 Windows 设备完成全流程实机验收**，欢迎提交 Issue 反馈。 |
| **Adobe Photoshop 往返验证** | ⚠️ 暂未全量实测 | PSD 已在 PhotoCraft 中重开并验证改字；未在 Photoshop 中逐项实测，不声称 Photoshop 往返 100% 无损。 |
| **文字与底条联动** | ℹ️ 各自独立可编辑 | 文字层与圆角底板/数据条分别可调，不默认自动随文字伸缩联动。 |

---

## 📄 开源许可与致谢

- 本项目文件采用 **[MIT License](LICENSE)** 开源。
- [`third_party/`](third_party/) 中的可选补丁基于开源项目 **[PhotoCraft](https://github.com/storytold/photocraft)** 的 MIT 许可提供，并保留上游许可证文件 [`third_party/photocraft-LICENSE-MIT`](third_party/photocraft-LICENSE-MIT)，版权归 ArtCraft Team 及贡献者所有。PhotoCraft 名称归其权利人所有，本项目为独立社区开源项目。
- 本仓库**不包含**任何 PhotoCraft 二进制程序、私人配置、令牌、商用字体或用户 PSD 源文件。
