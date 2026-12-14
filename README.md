# PPT倒计时软件 - 统信UOS / 麒麟 ARM

> PPT Presentation Countdown Timer for UOS / Kylin (ARM64 Linux)

专为统信 UOS / 麒麟 ARM 系统打造的演讲计时助手：一个常驻置顶的倒计时悬浮窗，
在 PPT 全屏放映时依然浮于幻灯片之上，帮助演讲者精准把控时间、不再超时。

A presentation countdown overlay for UOS / Kylin on ARM64 Linux. The timer
stays on top of everything — including full-screen slides — so speakers can
always see how much time is left.

![计时悬浮窗 / Countdown overlay](docs/screenshot.png)

---

## 关于安装包与源码 / About the binary and source code

**本仓库包含应用源码（`src/ppt_timer.py`），不包含 .deb 安装包。**

- 源码于 2026-12-13 从 `ppt-countdown-uos.deb`（包名 `ppt-timer`，版本
  **1.0**，arm64）中解包、反编译恢复：原源码文件（`8.py`，Python 3.7 +
  PyQt5，PyInstaller 打包）已遗失，恢复时仅去除了反编译工具的注释头与
  两处反编译伪影，逻辑与原包一致。
- `.deb` 安装包（约 65 MB，二进制）请从本项目的 [**GitHub Releases**](https://github.com/musieg/ppt-countdown-uos-arm/releases/tag/v1.0) 页面
  下载（v1.0 Release 附件）；也可以按下方“自行打包 .deb”
  从源码重新构建。
- 注意：使用手册（`manual.html`）描述的超时中央报警、负数计时、鼠标穿透
  等功能**不在这份 1.0 版恢复源码中**，应为后续版本（介绍页曾标注 v1.1）
  的功能，其源码未能恢复。当前版本以 .deb 的 control 版本号 **1.0** 为准。

**This repository contains the application source (`src/ppt_timer.py`) but
not the .deb package.**

- The source was recovered on 2026-12-13 by unpacking and decompiling
  `ppt-countdown-uos.deb` (package `ppt-timer`, version **1.0**, arm64;
  originally `8.py`, Python 3.7 + PyQt5, bundled with PyInstaller) after the
  original source was lost. Only decompiler header comments and two
  decompilation artifacts were cleaned up; the logic matches the shipped
  binary.
- Download the `.deb` package (~65 MB binary) from this project's
  [**GitHub Releases**](https://github.com/musieg/ppt-countdown-uos-arm/releases/tag/v1.0) page (v1.0 release asset), or rebuild it from source (see below).
- Note: the overtime central alert, negative counting and mouse-transparent
  alert described in the manual are **not in this recovered 1.0 source**;
  they presumably belonged to a later version (the landing page once said
  v1.1) whose source could not be recovered. Version **1.0** (from the .deb
  control file) is authoritative.

---

## 功能特性 / Features

以下为 1.0 版恢复源码实际实现的功能。/ Features actually implemented in
the recovered 1.0 source:

- **置顶悬浮**：Qt 置顶 + `wmctrl` + `xdotool` 三重机制，每 200 ms 重新置顶，
  PPT 全屏放映也压不住。/ Always-on-top overlay that stays above full-screen slides.
- **PPT 自动检测**：通过 `xprop` / `wmctrl` 自动识别 WPS、LibreOffice
  Impress、PowerPoint 等全屏放映，进入演示自动启动倒计时，退出放映自动
  停止并重置。/ Auto-detects full-screen presentation (WPS / LibreOffice
  Impress / PowerPoint), starts on entry, stops and resets on exit.
- **灵活时长**：右键菜单设置倒计时分钟数（默认 10 分钟），可开始 / 重新开始。
  / Configurable duration via right-click menu (default 10 minutes).
- **智能提醒**：最后 60 秒数字变红；归零后停在 `00:00` 并保持红色。
  / Turns red in the final 60 seconds and stays red at `00:00`.
- **投影仪自适应**：通过 `xrandr` 监控显示器变化，接投影仪 / 外接屏时自动
  重启倒计时。/ Restarts automatically when a projector / external display
  is connected.
- **可拖动**：左键拖动悬浮窗到任意位置（默认屏幕右上角，220 × 70 px，
  黑底白框青字）。/ Draggable window, top-right by default.

完整说明见 [manual.html](manual.html)（功能介绍与使用说明），
介绍页见 [index.html](index.html)。/ See [manual.html](manual.html) for the
full user manual (Chinese) and [index.html](index.html) for the landing page.

## 技术栈 / Tech stack

- **PyQt5** GUI（原包内置 Python 3.7、Qt 5.11.3；源码运行需 Python ≥ 3.6）
- 窗口置顶 / 检测：`wmctrl`、`xdotool`、`xprop`（x11-utils）、`xrandr`
  （x11-xserver-utils）
- 打包为 **arm64 `.deb`**：包名 `ppt-timer`，版本 **1.0**（PyInstaller
  单文件打包后装入 `/opt/ppt-timer/`）
- .deb 依赖：`libc6`、`libstdc++6`、`wmctrl`、`xdotool`、`x11-utils`
  （`xrandr` 由 x11-xserver-utils 提供，未写入 Depends，源码运行时请自备）

## 系统要求 / System requirements

- 统信 UOS 或麒麟（Kylin）系统，**ARM64** 架构
  （亦适用于 Deepin / Debian 系 Linux 桌面，见手册）
- X11 会话（Wayland 会话下请切换到 X11，否则置顶与全屏检测可能失效）
- 不支持 Windows / macOS 原生运行

- UOS or Kylin on **ARM64** (Deepin / Debian-based desktops also work, see manual)
- X11 session required (switch from Wayland if the overlay does not stay on top)
- No native Windows / macOS support

## 安装 / Installation

1. 从本项目的 [**GitHub Releases**](https://github.com/musieg/ppt-countdown-uos-arm/releases/tag/v1.0) 页面下载 `ppt-countdown-uos.deb`。
   / Download `ppt-countdown-uos.deb` from the [GitHub Releases](https://github.com/musieg/ppt-countdown-uos-arm/releases/tag/v1.0) page.
2. **双击安装（推荐）**：在文件管理器中双击 .deb，系统会调用应用商店 /
   软件包管理器完成安装。/ Double-click the .deb in the file manager (recommended).
3. **命令行安装（可选）** / Or from a terminal:

   ```bash
   sudo dpkg -i ppt-countdown-uos.deb
   # 如遇依赖问题 / if dependencies are missing:
   sudo apt-get install -f
   ```

4. 安装完成后，在启动器中搜索“PPT倒计时”即可打开。
   / Launch it by searching “PPT倒计时” in the app launcher.

## 从源码运行 / Run from source

```bash
# 系统工具（Debian / UOS / 麒麟）/ system tools
sudo apt install wmctrl xdotool x11-utils x11-xserver-utils
# Python 依赖 / Python dependency
pip install -r requirements.txt
# 启动（需 X11 会话）/ launch (X11 session required)
python3 src/ppt_timer.py
```

## 自行打包 .deb / Rebuild the .deb

原包结构：PyInstaller 单文件可执行程序装到 `/opt/ppt-timer/ppt-timer`，
桌面入口装到 `/usr/share/applications/ppt-timer.desktop`，control 文件见
`packaging/control`（Maintainer 为占位，请改成自己的）。在 arm64 机器上：

```bash
pip install pyinstaller PyQt5
pyinstaller --onefile --name ppt-timer src/ppt_timer.py
mkdir -p pkg/DEBIAN pkg/opt/ppt-timer pkg/usr/share/applications
cp dist/ppt-timer pkg/opt/ppt-timer/
cp packaging/control pkg/DEBIAN/control
cp packaging/ppt-timer.desktop pkg/usr/share/applications/
dpkg-deb --build pkg ppt-countdown-uos.deb
```

The original package installs a PyInstaller one-file binary to
`/opt/ppt-timer/ppt-timer` plus `packaging/ppt-timer.desktop`; see
`packaging/control` (replace the placeholder Maintainer). Build on arm64
with the commands above.

## 使用方法 / Usage

1. 启动后屏幕右上角出现倒计时框（默认 `10:00`）。
2. **右键**悬浮窗 → “设置倒计时时长”，输入分钟数。
3. 左键拖动可调整位置，避免遮挡 PPT 的 LOGO 或页码。
4. 打开 WPS / LibreOffice Impress，按 `F5` 全屏放映——倒计时自动启动。
5. 青色 = 时间充裕；红色 = 最后 60 秒，请收尾；归零停在 `00:00`。
6. 按 `Esc` 退出放映，倒计时自动重置，为下一位演讲者准备。

1. On launch, the timer appears at the top-right (default `10:00`).
2. **Right-click** it to set the duration in minutes.
3. Drag with the left mouse button to reposition.
4. Start your slideshow full-screen (`F5`) — the countdown starts automatically.
5. Cyan = plenty of time; red = final 60 seconds; it stops at `00:00`.
6. Press `Esc` to exit the slideshow; the timer resets for the next speaker.

演讲前例行检查：接好投影仪 → 右键设好时长 → `F5` 验证自动启动 → 开讲。
不要在同一台机器上启动多份实例（会互相抢置顶导致闪烁）。

## 仓库结构 / Repository layout

| 文件 / File | 说明 / Description |
| --- | --- |
| `src/ppt_timer.py` | 应用源码（从 .deb 1.0 反编译恢复，原文件名 `8.py`） |
| `requirements.txt` | Python 依赖（PyQt5） |
| `packaging/control` | .deb control 文件（Maintainer 为占位） |
| `packaging/ppt-timer.desktop` | 桌面入口文件 |
| `index.html` | 产品介绍 / 下载页（下载按钮指向 GitHub Releases） |
| `manual.html` | 功能介绍与使用说明手册 |
| `README.md` | 本文件 |
| `LICENSE` | MIT 许可证 |

> .deb 二进制不在仓库内，请从 GitHub Releases 下载或按上文自行打包。
> The .deb binary is not in this repo — download it from GitHub Releases
> or rebuild it as described above.

## 截图 / Screenshots

<!-- TODO(maintainer): 在 docs/screenshots/ 下添加真实截图（悬浮窗、右键菜单、超时报警），并在此处引用。 -->

暂无真实截图（介绍页中的预览图为 CSS 示意）。欢迎维护者补充：
悬浮窗、右键菜单、超时报警三张图放入 `docs/screenshots/`。

No real screenshots yet (the landing-page preview is a CSS mock-up).
Maintainer: please add overlay / context-menu / overtime-alert screenshots
under `docs/screenshots/`.

## 许可证 / License

本仓库内容（源码、介绍页、手册与文档）以 [MIT License](LICENSE) 发布，
版权所有 © 2026 Yan。

注意：.deb 二进制内含 PyQt5 / Qt 等第三方组件，维护者通过 Releases 分发
前请确认其许可合规性（PyQt5 为 GPL / 商业双许可）。

The contents of this repository (source, landing page, manual, docs) are
released under the [MIT License](LICENSE), © 2026 Yan.

Note: the .deb binary bundles third-party components such as PyQt5 / Qt —
please verify license compliance before distributing it via Releases
(PyQt5 is dual-licensed GPL / commercial).
