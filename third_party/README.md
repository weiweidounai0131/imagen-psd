# 可选：源码桥接补丁

此补丁来自基于 PhotoCraft `45066c48292e92229ada3459a83453439514c83d`（0.23.1）的独立构建，增加桌面桥接下受读目录限制的 `app.place`，供配套 MCP `doc_place` 使用。它不适用于任意版本，更新源码后须重新审查及验证。上游原始代码及其许可见 [PhotoCraft 仓库](https://github.com/storytold/photocraft) 和本目录 `photocraft-LICENSE-MIT`。该补丁与官方发布版不同，请将成品安装在独立位置，不覆盖官方应用。

有 Rust 编译环境的开发者可在干净的上游源码中核对基准提交后执行 `git apply --check /补丁的绝对路径/photocraft-v0.23.1-bridge.patch`；检查通过后执行 `git apply`。本机 macOS 上，提供与该源码 `craft-i18n.rev` 指定版本相符的官方语言文件目录，并执行：

```sh
CRAFT_I18N_DIR="/语言包绝对路径" CRAFT_I18N_REQUIRED=1 cargo build -p photocraft -p photocraft-cli -j 4
```

从产生的构建产物中同时取得相同构建的桌面程序和 CLI，保留在独立目录，在本项目用户配置中分别指定。路径应以实际构建输出为准。获取源码、安装 Rust 和语言资源参考对应版本的上游文档；不要用不匹配版本的语言包。此处仅有 macOS 构建经验，Windows 的依赖、构建、图形界面和置入路径未经过实机验证，不能保证相同命令直接适用。编译后须独立检查目录内置入、目录外拒绝、可见窗口顺序、保存和重开；补丁不会自动升级。若无需直接置入，可先试官方版和可见窗口复制方案。
