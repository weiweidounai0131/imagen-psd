# 跨平台安装与连接

每次换电脑先确认操作系统、架构、Python/Pillow 依赖、PhotoCraft 桌面程序和与之配套的 CLI。运行技能目录中的 `scripts/photocraft_setup.py check`；Python 需 3.9 或更新。脚本输出 JSON，默认只做环境检测、不擅自改写宿主全局 MCP 配置。若缺少拆图所需的 `Pillow`，可显式执行 `scripts/photocraft_setup.py check --install-deps` 自动安装当前 Python 环境的 `Pillow`；若找不到 Python 或 PhotoCraft，脚本会返回对应系统的官方安装渠道与步骤供用户确认完成。

- macOS：从 [PhotoCraft 官方发布页](https://github.com/storytold/photocraft/releases/latest) 选择与硬件匹配的应用（Apple Silicon / Intel）与配套 CLI；应用内有 CLI 时可直接使用，若发布包将 CLI 单独提供则同时获取。Windows：按架构（x64 / ARM64）选择官方安装程序或便携版以及同版本 CLI。以对应发布页文件清单为准。向用户提供官方链接及所需步骤，按当前环境允许的交互完成安装，不从未知地址下载，不禁用系统签名校验或绕过安全提示；不要索取管理员密码。
- 有安装但不在默认位置时，可在 `check` 前加入 `--app 程序绝对路径 --cli CLI绝对路径`。也可设置 `PHOTOCRAFT_APP`、`PHOTOCRAFT_CLI`，或者在本机用户配置文件记录 `{"app":"…","cli":"…"}`。前者优先级：命令行、环境变量、用户配置、自动查找；指定路径错误时不会悄悄改用别的版本。配置不存令牌，不能放入公开仓库。
- 默认配置路径：macOS 为 `~/Library/Application Support/imagen-psd/config.json`（兼容旧路径 `photocraft-layered-rebuild/config.json`）；Windows 为 `%APPDATA%\imagen-psd\config.json`（兼容旧路径 `photocraft-layered-rebuild\config.json`）。实际生效路径以脚本输出为准。应用和 CLI 的版本不一致、缺少参数或无法启动时提示原因并停止；不要猜测新版协议与旧版一致。
- `python3 <技能目录>/scripts/photocraft_setup.py start --read-root <素材目录> --write-root <输出目录>`；Windows 使用 `py -3` 并在 PowerShell 给路径加引号。必要时在 `start` 前同样提供 `--app` 和 `--cli`。目录必须存在，仅授予本次项目所需目录，不使用整个用户目录；Windows 为独立实例传 `--new-instance`。脚本创建私有令牌目录、监听 127.0.0.1、初始化 MCP 并读取 `ui_inspect` 中的窗口和会话；返回 `ready` 和 `connection.command/args` 才说明验证通过。结果中令牌**文件路径**用于配置，不读取或泄露文件内容。Windows 的用户 ACL 设置失败则停止。
- 新窗口可能因软件单实例行为退出，或有用户会话已运行：保留用户现有窗口，不强制关闭、不丢弃未保存工作；解释并按实际版本官方指南连接已有获授权会话或先保存后由用户操作。启动失败不等于已创建的进程一定停止，检查后再重试。自动选端口仍有竞争窗口，端口冲突时检查实际进程后重试。
- 将返回的命令与参数接入当前 MCP 宿主支持的配置格式或通过可用的 stdio 客户端连接。配置方式因客户端而异，不假称配置已生效，也不要擅自改写用户全局配置。执行 `tools/list` 与 `ui_inspect` 再确认目标窗口；不要用普通 `photocraft-cli mcp` 默认为已连接界面，它可能以无窗口模式运行。桌面进程而非桥接 CLI 持有读写目录授权。
- 如版本不支持上述明确桥接参数，查阅该已安装版本文档，或先暂停并说明不兼容；不要把主分支文档当作已安装版本的实际能力。启动时不假设 `doc_place` 可用，在临时文档验证。授权内仍拒绝时按 [PhotoCraft 连接与操作](photocraft.md) 使用复制粘贴或界面选择文件，提前说明会使用系统剪贴板，不绕过文件策略。只在明确授权且验证补丁版本匹配时使用独立修复版，不覆盖官方应用。

目前实机验证仅限本项目维护者的 macOS / Apple Silicon / PhotoCraft 0.23.1 修复版；Windows 路径与权限分支仅可通过自动化模拟验证，不能当作 Windows 实机验收。不同机器、架构和版本需重新验证 `check`、启动、实际界面、逐层写入、保存与重开。
