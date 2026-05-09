<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Version-1.0.0-orange.svg" alt="Version 1.0.0">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Encryption-AES--256--GCM-red.svg" alt="AES-256-GCM">
</p>

<h1 align="center">🔒 PixelVault</h1>

<p align="center">
  <b>轻量级本地优先图片加密保险库</b><br>
  <i>Lightweight Local-First Image Encryption Vault</i>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

# 🎉 项目介绍

> **PixelVault** 是一款纯 Python 实现的轻量级本地图片加密保险库。你的图片安全地存储在你的设备上，绝不离开你的掌控。

## 为什么选择 PixelVault？

- 🔒 **纯 Python 实现 AES-256-GCM 加密** —— 无需安装任何第三方加密库，安全可控
- 📦 **零外部依赖** —— 仅需 Python 3.8+ 标准库，`pip install` 都不需要
- 💻 **双界面体验** —— 精美的终端 TUI + 内置 Web UI，随心切换
- 🏷️ **智能标签管理** —— 8 大预设分类，模糊搜索，快速定位
- 🖼️ **广泛格式支持** —— PNG、JPEG、GIF、BMP、WebP、TIFF、ICO、SVG 全覆盖
- 🌍 **跨平台运行** —— Windows、macOS、Linux 通用

## 项目结构

```
PixelVault/
├── pixelvault.py          # CLI/TUI 入口
├── pixelvault-web.py      # Web UI 入口
├── src/
│   ├── __init__.py        # 包初始化
│   ├── crypto.py          # AES-256-GCM 加密引擎（纯 Python 实现）
│   ├── vault.py           # 保险库存储管理器
│   ├── image_processor.py # 图片处理工具（元数据提取、缩略图生成）
│   ├── password.py        # 密码强度检测器
│   ├── tui.py             # 终端用户界面
│   └── web.py             # Web UI 服务器
├── tests/
│   └── test_pixelvault.py # 31 个单元测试
├── .gitignore
└── README.md
```

---

# ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔐 **AES-256-GCM 加密** | 纯 Python 从零实现，PBKDF2 密钥派生（60 万次迭代），无需任何外部加密库 |
| 🏷️ **智能标签系统** | 8 大预设分类：文档、凭证、截图、照片、私密、工作、收藏、其他 |
| 🔍 **模糊搜索** | 支持按名称和标签进行模糊匹配，快速定位目标图片 |
| 💪 **密码强度检测** | 实时评估密码强度（0-100 分），提供详细改进建议 |
| 📥 **批量导入导出** | 支持批量导入图片和批量导出解密文件 |
| 🔑 **主密码更换** | 更换主密码时自动对所有文件进行重新加密 |
| 🎨 **精美 TUI 界面** | 基于 ANSI 颜色的终端界面，清晰美观 |
| 🌐 **内置 Web UI** | 基于 `http.server` 的 Web 界面，无需额外依赖，浏览器即可操作 |
| 🖼️ **多格式支持** | PNG、JPEG、GIF、BMP、WebP、TIFF、ICO、SVG |
| 📊 **元数据提取** | 自动提取图片尺寸、格式、文件大小、SHA-256 哈希等信息 |
| 🖼️ **缩略图生成** | 自动生成缩略图，在列表中快速预览 |
| 📈 **统计面板** | 保险库使用情况统计，存储空间分析 |
| 💻 **跨平台** | 完美支持 Windows、macOS、Linux |

---

# 🚀 快速开始

## 环境要求

> **仅需 Python 3.8+** —— 不需要 pip install，不需要任何第三方库！

检查 Python 版本：

```bash
python --version
# 或
python3 --version
```

## 安装

```bash
# 克隆项目
git clone https://github.com/your-username/PixelVault.git
cd PixelVault
```

> 就这么简单！无需 `pip install`，无需虚拟环境，开箱即用。

## 三步上手

### 第一步：启动程序

```bash
python pixelvault.py
```

### 第二步：创建保险库

首次运行会引导你创建一个新的保险库：

```
╔══════════════════════════════════════════════════╗
║   🔒 PixelVault - 图片加密保险库                  ║
║   Lightweight Local-First Image Encryption Vault  ║
╚══════════════════════════════════════════════════╝

[1] 创建新保险库
[2] 打开已有保险库
[3] 退出
```

### 第三步：导入图片

创建保险库后，即可导入图片进行加密存储：

```
请选择操作:
[1] 导入图片
[2] 导出图片
[3] 查看图片列表
[4] 搜索图片
[5] 保险库统计
[6] 更改主密码
[7] 锁定保险库
```

---

# 📖 详细使用指南

## CLI 命令行模式

```bash
# 交互式 TUI 模式（推荐）
python pixelvault.py

# 创建新保险库
python pixelvault.py create

# 解锁已有保险库
python pixelvault.py unlock

# 导入图片（支持标签）
python pixelvault.py import <保险库路径> <图片文件> [标签...]

# 导出图片
python pixelvault.py export <保险库路径> <图片ID> <输出路径>
```

## Web UI 模式

```bash
# 启动 Web UI 服务器
python pixelvault-web.py --vault <保险库路径> --password <主密码>

# 自定义主机和端口
python pixelvault-web.py --vault <保险库路径> --password <主密码> --host 0.0.0.0 --port 9090

# 不自动打开浏览器
python pixelvault-web.py --vault <保险库路径> --password <主密码> --no-browser
```

启动后，在浏览器中访问 `http://localhost:8420` 即可使用 Web 界面管理你的保险库。

## TUI 交互式模式功能详解

### 📥 导入图片

- 支持单文件和批量导入
- 自动识别图片格式
- 自动提取元数据（尺寸、格式、大小、哈希）
- 自动生成缩略图
- 支持添加自定义标签

### 📤 导出图片

- 按图片 ID 精确导出
- 自动解密还原原始文件
- 支持批量导出

### 🔍 搜索图片

- 按名称模糊搜索
- 按标签筛选
- 按分类过滤

### 📊 保险库统计

- 图片总数统计
- 存储空间占用分析
- 分类分布概览
- 最近导入记录

### 🔑 更改主密码

- 密码强度实时检测
- 更换密码后自动重新加密所有文件
- 确保数据安全无缝迁移

## 密码强度说明

| 等级 | 分数 | 说明 |
|------|------|------|
| 🔴 极弱 | 0-20 | 非常不安全，极易被破解 |
| 🟠 弱 | 21-40 | 安全性不足，建议加强 |
| 🟡 中等 | 41-60 | 基本安全，仍有提升空间 |
| 🔵 强 | 61-80 | 安全性良好 |
| 🟢 极强 | 81-100 | 非常安全 |

密码强度评估维度：
- 长度（建议 12 位以上）
- 大小写字母混合
- 数字包含
- 特殊字符包含
- 常见密码检测
- 键盘模式检测
- 字符多样性

## 支持的图片格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| PNG | `.png` | 便携式网络图形 |
| JPEG | `.jpg` `.jpeg` | 联合图像专家组格式 |
| GIF | `.gif` | 图形交换格式 |
| BMP | `.bmp` | 位图格式 |
| WebP | `.webp` | Google 现代图片格式 |
| TIFF | `.tiff` `.tif` | 标记图像文件格式 |
| ICO | `.ico` | 图标格式 |
| SVG | `.svg` | 可缩放矢量图形 |

---

# 💡 设计思路与迭代规划

## 设计哲学

### 🔒 安全优先

- **AES-256-GCM**：采用目前最安全的对称加密算法之一，提供机密性和完整性双重保障
- **PBKDF2 密钥派生**：60 万次迭代，有效抵御暴力破解
- **本地优先**：所有数据存储在本地设备，不经过任何第三方服务器
- **零网络通信**：程序不发起任何网络请求，完全离线运行

### 🪶 轻量至上

- **零外部依赖**：整个项目仅使用 Python 标准库
- **纯 Python 加密**：AES-256-GCM 完全从零实现，不依赖 `pycryptodome` 等加密库
- **即开即用**：无需安装步骤，下载即用

### 🎨 用户体验

- **双界面**：TUI 适合终端用户，Web UI 适合图形界面用户
- **智能标签**：预设分类 + 自定义标签，灵活组织
- **实时反馈**：密码强度、操作进度、统计信息一目了然

## 技术架构

```
┌─────────────────────────────────────────────┐
│                  用户界面层                   │
│         ┌──────────┐  ┌──────────┐          │
│         │   TUI    │  │  Web UI  │          │
│         └────┬─────┘  └────┬─────┘          │
├──────────────┼─────────────┼────────────────┤
│              │      业务逻辑层 │               │
│         ┌────┴─────────────┴────┐            │
│         │     VaultManager      │            │
│         └────┬─────────────┬────┘            │
├──────────────┼─────────────┼────────────────┤
│              │      基础服务层  │               │
│    ┌─────────┴──┐  ┌───────┴────────┐       │
│    │CryptoEngine│  │ImageProcessor  │       │
│    └────────────┘  └────────────────┘       │
│    ┌────────────┐  ┌────────────────┐       │
│    │PasswordChk │  │  HTTP Server   │       │
│    └────────────┘  └────────────────┘       │
├─────────────────────────────────────────────┤
│              Python 标准库                    │
└─────────────────────────────────────────────┘
```

## 迭代规划

### v1.0.0（当前版本）✅

- [x] AES-256-GCM 纯 Python 加密引擎
- [x] 保险库创建与管理
- [x] 图片导入/导出
- [x] 智能标签系统
- [x] 模糊搜索
- [x] 密码强度检测
- [x] 批量操作
- [x] 主密码更换
- [x] TUI 终端界面
- [x] Web UI 服务器
- [x] 图片元数据提取
- [x] 缩略图生成
- [x] 统计面板
- [x] 31 个单元测试

### v1.1.0（计划中）

- [ ] 图片预览功能（TUI 内嵌预览）
- [ ] 拖拽导入（Web UI）
- [ ] 保险库备份与恢复
- [ ] 导入/导出进度条
- [ ] 图片收藏夹

### v1.2.0（远期规划）

- [ ] 多保险库管理
- [ ] 保险库间图片迁移
- [ ] 自动过期清理
- [ ] 命令行自动补全
- [ ] 配置文件支持

### v2.0.0（愿景）

- [ ] 端到端加密云同步
- [ ] 移动端适配（响应式 Web UI）
- [ ] 浏览器扩展集成
- [ ] 双因素认证支持

---

# 📦 打包与部署指南

## 使用 PyInstaller 打包为可执行文件

### 安装 PyInstaller

```bash
pip install pyinstaller
```

### 打包 TUI 版本

```bash
# 单文件模式
pyinstaller --onefile --name PixelVault pixelvault.py

# 目录模式（启动更快）
pyinstaller --onedir --name PixelVault pixelvault.py
```

### 打包 Web 版本

```bash
pyinstaller --onefile --name PixelVault-Web pixelvault-web.py
```

### 打包参数说明

```bash
# 添加图标（Windows .ico / macOS .icns）
pyinstaller --onefile --icon=app.ico --name PixelVault pixelvault.py

# 添加版本信息
pyinstaller --onefile --version-file=version.txt --name PixelVault pixelvault.py

# 隐藏控制台窗口（仅 Windows GUI 模式）
pyinstaller --onefile --noconsole --name PixelVault pixelvault.py

# UPX 压缩（需要安装 UPX）
pyinstaller --onefile --upx-dir=/path/to/upx --name PixelVault pixelvault.py
```

### 跨平台打包

| 平台 | 打包命令 | 输出 |
|------|----------|------|
| Windows | `pyinstaller --onefile --name PixelVault.exe pixelvault.py` | `.exe` |
| macOS | `pyinstaller --onefile --name PixelVault pixelvault.py` | 可执行文件 |
| Linux | `pyinstaller --onefile --name PixelVault pixelvault.py` | ELF 可执行文件 |

> **注意**：PyInstaller 不支持跨平台打包，请在目标平台上执行打包操作。

## 使用 zipapp 打包为 Python 应用

```bash
# 将项目打包为 .pyz 文件
python -m zipapp PixelVault/ -o PixelVault.pyz -m "pixelvault:main"

# 运行
python PixelVault.pyz
```

## Docker 部署（Web UI）

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .

EXPOSE 8420

CMD ["python", "pixelvault-web.py", "--host", "0.0.0.0", "--port", "8420"]
```

```bash
# 构建镜像
docker build -t pixelvault .

# 运行容器
docker run -d \
  -p 8420:8420 \
  -v ~/pixelvault-data:/app/data \
  pixelvault \
  --vault /app/data/myvault \
  --password "your-password"
```

## 系统服务部署（Linux）

### systemd 服务

```ini
# /etc/systemd/system/pixelvault-web.service
[Unit]
Description=PixelVault Web UI
After=network.target

[Service]
Type=simple
User=pixelvault
WorkingDirectory=/opt/pixelvault
ExecStart=/usr/bin/python3 /opt/pixelvault/pixelvault-web.py \
  --vault /var/lib/pixelvault/vault \
  --password your-password \
  --host 127.0.0.1 \
  --port 8420
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# 启用并启动服务
sudo systemctl daemon-reload
sudo systemctl enable pixelvault-web
sudo systemctl start pixelvault-web
```

---

# 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、功能建议，还是直接提交代码。

## 贡献流程

1. **Fork** 本仓库
2. 创建你的功能分支：`git checkout -b feature/amazing-feature`
3. 提交你的改动：`git commit -m 'Add some amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

## 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/your-username/PixelVault.git
cd PixelVault

# 运行测试
python -m pytest tests/ -v

# 或直接运行
python -m unittest tests.test_pixelvault -v
```

## 代码规范

- 遵循 PEP 8 编码规范
- 添加适当的注释和文档字符串
- 确保所有测试通过后再提交 PR
- 新功能请附带对应的单元测试

## 提交 Issue

提交 Issue 时，请尽量包含以下信息：

- **操作系统**和 **Python 版本**
- **问题描述**（详细复现步骤）
- **期望行为**和**实际行为**
- **错误日志**（如有）
- **截图**（如有）

---

# 📄 开源协议

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源。

```
MIT License

Copyright (c) 2024 PixelVault Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <b>PixelVault Team</b>
</p>

---
---

<a id="繁體中文"></a>

<h1 align="center">🔒 PixelVault</h1>

<p align="center">
  <b>輕量級本地優先圖片加密保險庫</b><br>
  <i>Lightweight Local-First Image Encryption Vault</i>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

---

# 🎉 專案介紹

> **PixelVault** 是一款純 Python 實作的輕量級本地圖片加密保險庫。你的圖片安全地儲存在你的裝置上，絕不離開你的掌控。

## 為什麼選擇 PixelVault？

- 🔒 **純 Python 實作 AES-256-GCM 加密** —— 無需安裝任何第三方加密函式庫，安全可控
- 📦 **零外部依賴** —— 僅需 Python 3.8+ 標準函式庫，`pip install` 都不需要
- 💻 **雙介面體驗** —— 精美的終端 TUI + 內建 Web UI，隨心切換
- 🏷️ **智慧標籤管理** —— 8 大預設分類，模糊搜尋，快速定位
- 🖼️ **廣泛格式支援** —— PNG、JPEG、GIF、BMP、WebP、TIFF、ICO、SVG 全覆蓋
- 🌍 **跨平台運行** —— Windows、macOS、Linux 通用

## 專案結構

```
PixelVault/
├── pixelvault.py          # CLI/TUI 進入點
├── pixelvault-web.py      # Web UI 進入點
├── src/
│   ├── __init__.py        # 套件初始化
│   ├── crypto.py          # AES-256-GCM 加密引擎（純 Python 實作）
│   ├── vault.py           # 保險庫儲存管理器
│   ├── image_processor.py # 圖片處理工具（元資料提取、縮圖生成）
│   ├── password.py        # 密碼強度檢測器
│   ├── tui.py             # 終端使用者介面
│   └── web.py             # Web UI 伺服器
├── tests/
│   └── test_pixelvault.py # 31 個單元測試
├── .gitignore
└── README.md
```

---

# ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔐 **AES-256-GCM 加密** | 純 Python 從零實作，PBKDF2 金鑰派生（60 萬次疊代），無需任何外部加密函式庫 |
| 🏷️ **智慧標籤系統** | 8 大預設分類：文件、憑證、截圖、照片、私密、工作、收藏、其他 |
| 🔍 **模糊搜尋** | 支援按名稱和標籤進行模糊比對，快速定位目標圖片 |
| 💪 **密碼強度檢測** | 即時評估密碼強度（0-100 分），提供詳細改進建議 |
| 📥 **批次匯入匯出** | 支援批次匯入圖片和批次匯出解密檔案 |
| 🔑 **主密碼變更** | 變更主密碼時自動對所有檔案進行重新加密 |
| 🎨 **精美 TUI 介面** | 基於 ANSI 顏色的終端介面，清晰美觀 |
| 🌐 **內建 Web UI** | 基於 `http.server` 的 Web 介面，無需額外依賴，瀏覽器即可操作 |
| 🖼️ **多格式支援** | PNG、JPEG、GIF、BMP、WebP、TIFF、ICO、SVG |
| 📊 **元資料提取** | 自動提取圖片尺寸、格式、檔案大小、SHA-256 雜湊等資訊 |
| 🖼️ **縮圖生成** | 自動生成縮圖，在清單中快速預覽 |
| 📈 **統計面板** | 保險庫使用情況統計，儲存空間分析 |
| 💻 **跨平台** | 完美支援 Windows、macOS、Linux |

---

# 🚀 快速開始

## 環境需求

> **僅需 Python 3.8+** —— 不需要 pip install，不需要任何第三方函式庫！

檢查 Python 版本：

```bash
python --version
# 或
python3 --version
```

## 安裝

```bash
# 複製專案
git clone https://github.com/your-username/PixelVault.git
cd PixelVault
```

> 就這麼簡單！無需 `pip install`，無需虛擬環境，開箱即用。

## 三步上手

### 第一步：啟動程式

```bash
python pixelvault.py
```

### 第二步：建立保險庫

首次執行會引導你建立一個新的保險庫：

```
╔══════════════════════════════════════════════════╗
║   🔒 PixelVault - 圖片加密保險庫                  ║
║   Lightweight Local-First Image Encryption Vault  ║
╚══════════════════════════════════════════════════╝

[1] 建立新保險庫
[2] 開啟已有保險庫
[3] 退出
```

### 第三步：匯入圖片

建立保險庫後，即可匯入圖片進行加密儲存：

```
請選擇操作:
[1] 匯入圖片
[2] 匯出圖片
[3] 檢視圖片清單
[4] 搜尋圖片
[5] 保險庫統計
[6] 變更主密碼
[7] 鎖定保險庫
```

---

# 📖 詳細使用指南

## CLI 命令列模式

```bash
# 互動式 TUI 模式（推薦）
python pixelvault.py

# 建立新保險庫
python pixelvault.py create

# 解鎖已有保險庫
python pixelvault.py unlock

# 匯入圖片（支援標籤）
python pixelvault.py import <保險庫路徑> <圖片檔案> [標籤...]

# 匯出圖片
python pixelvault.py export <保險庫路徑> <圖片ID> <輸出路徑>
```

## Web UI 模式

```bash
# 啟動 Web UI 伺服器
python pixelvault-web.py --vault <保險庫路徑> --password <主密碼>

# 自訂主機和連接埠
python pixelvault-web.py --vault <保險庫路徑> --password <主密碼> --host 0.0.0.0 --port 9090

# 不自動開啟瀏覽器
python pixelvault-web.py --vault <保險庫路徑> --password <主密碼> --no-browser
```

啟動後，在瀏覽器中存取 `http://localhost:8420` 即可使用 Web 介面管理你的保險庫。

## TUI 互動式模式功能詳解

### 📥 匯入圖片

- 支援單檔案和批次匯入
- 自動識別圖片格式
- 自動提取元資料（尺寸、格式、大小、雜湊）
- 自動生成縮圖
- 支援新增自訂標籤

### 📤 匯出圖片

- 按圖片 ID 精確匯出
- 自動解密還原原始檔案
- 支援批次匯出

### 🔍 搜尋圖片

- 按名稱模糊搜尋
- 按標籤篩選
- 按分類過濾

### 📊 保險庫統計

- 圖片總數統計
- 儲存空間佔用分析
- 分類分布概覽
- 最近匯入記錄

### 🔑 變更主密碼

- 密碼強度即時檢測
- 變更密碼後自動重新加密所有檔案
- 確保資料安全無縫遷移

## 密碼強度說明

| 等級 | 分數 | 說明 |
|------|------|------|
| 🔴 極弱 | 0-20 | 非常不安全，極易被破解 |
| 🟠 弱 | 21-40 | 安全性不足，建議加強 |
| 🟡 中等 | 41-60 | 基本安全，仍有提升空間 |
| 🔵 強 | 61-80 | 安全性良好 |
| 🟢 極強 | 81-100 | 非常安全 |

密碼強度評估維度：
- 長度（建議 12 位以上）
- 大小寫字母混合
- 數字包含
- 特殊字元包含
- 常見密碼檢測
- 鍵盤模式檢測
- 字元多樣性

## 支援的圖片格式

| 格式 | 副檔名 | 說明 |
|------|--------|------|
| PNG | `.png` | 可攜式網路圖形 |
| JPEG | `.jpg` `.jpeg` | 聯合圖片專家小組格式 |
| GIF | `.gif` | 圖形交換格式 |
| BMP | `.bmp` | 點陣圖格式 |
| WebP | `.webp` | Google 現代圖片格式 |
| TIFF | `.tiff` `.tif` | 標記圖像檔案格式 |
| ICO | `.ico` | 圖示格式 |
| SVG | `.svg` | 可縮放向量圖形 |

---

# 💡 設計思路與迭代規劃

## 設計哲學

### 🔒 安全優先

- **AES-256-GCM**：採用目前最安全的對稱加密演算法之一，提供機密性和完整性雙重保障
- **PBKDF2 金鑰派生**：60 萬次疊代，有效抵禦暴力破解
- **本地優先**：所有資料儲存在本地裝置，不經過任何第三方伺服器
- **零網路通訊**：程式不發起任何網路請求，完全離線運行

### 🪶 輕量至上

- **零外部依賴**：整個專案僅使用 Python 標準函式庫
- **純 Python 加密**：AES-256-GCM 完全從零實作，不依賴 `pycryptodome` 等加密函式庫
- **即開即用**：無需安裝步驟，下載即用

### 🎨 使用者體驗

- **雙介面**：TUI 適合終端使用者，Web UI 適合圖形介面使用者
- **智慧標籤**：預設分類 + 自訂標籤，靈活組織
- **即時回饋**：密碼強度、操作進度、統計資訊一目了然

## 技術架構

```
┌─────────────────────────────────────────────┐
│                  使用者介面層                  │
│         ┌──────────┐  ┌──────────┐          │
│         │   TUI    │  │  Web UI  │          │
│         └────┬─────┘  └────┬─────┘          │
├──────────────┼─────────────┼────────────────┤
│              │      業務邏輯層  │               │
│         ┌────┴─────────────┴────┐            │
│         │     VaultManager      │            │
│         └────┬─────────────┬────┘            │
├──────────────┼─────────────┼────────────────┤
│              │      基礎服務層  │               │
│    ┌─────────┴──┐  ┌───────┴────────┐       │
│    │CryptoEngine│  │ImageProcessor  │       │
│    └────────────┘  └────────────────┘       │
│    ┌────────────┐  ┌────────────────┐       │
│    │PasswordChk │  │  HTTP Server   │       │
│    └────────────┘  └────────────────┘       │
├─────────────────────────────────────────────┤
│              Python 標準函式庫                │
└─────────────────────────────────────────────┘
```

## 迭代規劃

### v1.0.0（目前版本）✅

- [x] AES-256-GCM 純 Python 加密引擎
- [x] 保險庫建立與管理
- [x] 圖片匯入/匯出
- [x] 智慧標籤系統
- [x] 模糊搜尋
- [x] 密碼強度檢測
- [x] 批次操作
- [x] 主密碼變更
- [x] TUI 終端介面
- [x] Web UI 伺服器
- [x] 圖片元資料提取
- [x] 縮圖生成
- [x] 統計面板
- [x] 31 個單元測試

### v1.1.0（規劃中）

- [ ] 圖片預覽功能（TUI 內嵌預覽）
- [ ] 拖放匯入（Web UI）
- [ ] 保險庫備份與還原
- [ ] 匯入/匯出進度條
- [ ] 圖片收藏夾

### v1.2.0（遠期規劃）

- [ ] 多保險庫管理
- [ ] 保險庫間圖片遷移
- [ ] 自動過期清理
- [ ] 命令列自動補全
- [ ] 設定檔支援

### v2.0.0（願景）

- [ ] 端到端加密雲端同步
- [ ] 行動裝置適配（響應式 Web UI）
- [ ] 瀏覽器擴充功能整合
- [ ] 雙因素驗證支援

---

# 📦 打包與部署指南

## 使用 PyInstaller 打包為可執行檔

### 安裝 PyInstaller

```bash
pip install pyinstaller
```

### 打包 TUI 版本

```bash
# 單檔案模式
pyinstaller --onefile --name PixelVault pixelvault.py

# 目錄模式（啟動更快）
pyinstaller --onedir --name PixelVault pixelvault.py
```

### 打包 Web 版本

```bash
pyinstaller --onefile --name PixelVault-Web pixelvault-web.py
```

### 打包參數說明

```bash
# 新增圖示（Windows .ico / macOS .icns）
pyinstaller --onefile --icon=app.ico --name PixelVault pixelvault.py

# 新增版本資訊
pyinstaller --onefile --version-file=version.txt --name PixelVault pixelvault.py

# 隱藏主控台視窗（僅 Windows GUI 模式）
pyinstaller --onefile --noconsole --name PixelVault pixelvault.py

# UPX 壓縮（需要安裝 UPX）
pyinstaller --onefile --upx-dir=/path/to/upx --name PixelVault pixelvault.py
```

### 跨平台打包

| 平台 | 打包命令 | 輸出 |
|------|----------|------|
| Windows | `pyinstaller --onefile --name PixelVault.exe pixelvault.py` | `.exe` |
| macOS | `pyinstaller --onefile --name PixelVault pixelvault.py` | 可執行檔 |
| Linux | `pyinstaller --onefile --name PixelVault pixelvault.py` | ELF 可執行檔 |

> **注意**：PyInstaller 不支援跨平台打包，請在目標平台上執行打包操作。

## 使用 zipapp 打包為 Python 應用程式

```bash
# 將專案打包為 .pyz 檔案
python -m zipapp PixelVault/ -o PixelVault.pyz -m "pixelvault:main"

# 執行
python PixelVault.pyz
```

## Docker 部署（Web UI）

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .

EXPOSE 8420

CMD ["python", "pixelvault-web.py", "--host", "0.0.0.0", "--port", "8420"]
```

```bash
# 建置映像
docker build -t pixelvault .

# 執行容器
docker run -d \
  -p 8420:8420 \
  -v ~/pixelvault-data:/app/data \
  pixelvault \
  --vault /app/data/myvault \
  --password "your-password"
```

## 系統服務部署（Linux）

### systemd 服務

```ini
# /etc/systemd/system/pixelvault-web.service
[Unit]
Description=PixelVault Web UI
After=network.target

[Service]
Type=simple
User=pixelvault
WorkingDirectory=/opt/pixelvault
ExecStart=/usr/bin/python3 /opt/pixelvault/pixelvault-web.py \
  --vault /var/lib/pixelvault/vault \
  --password your-password \
  --host 127.0.0.1 \
  --port 8420
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# 啟用並啟動服務
sudo systemctl daemon-reload
sudo systemctl enable pixelvault-web
sudo systemctl start pixelvault-web
```

---

# 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 回報、功能建議，還是直接提交程式碼。

## 貢獻流程

1. **Fork** 本儲存庫
2. 建立你的功能分支：`git checkout -b feature/amazing-feature`
3. 提交你的變更：`git commit -m 'Add some amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

## 開發環境設定

```bash
# 複製儲存庫
git clone https://github.com/your-username/PixelVault.git
cd PixelVault

# 執行測試
python -m pytest tests/ -v

# 或直接執行
python -m unittest tests.test_pixelvault -v
```

## 程式碼規範

- 遵循 PEP 8 編碼規範
- 新增適當的註解和文件字串
- 確保所有測試通過後再提交 PR
- 新功能請附帶對應的單元測試

## 提交 Issue

提交 Issue 時，請盡量包含以下資訊：

- **作業系統**和 **Python 版本**
- **問題描述**（詳細重現步驟）
- **期望行為**和**實際行為**
- **錯誤日誌**（如有）
- **截圖**（如有）

---

# 📄 開源協議

本專案基於 [MIT License](https://opensource.org/licenses/MIT) 開源。

```
MIT License

Copyright (c) 2024 PixelVault Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <b>PixelVault Team</b>
</p>

---
---

<a id="english"></a>

<h1 align="center">🔒 PixelVault</h1>

<p align="center">
  <b>Lightweight Local-First Image Encryption Vault</b><br>
  <i>Your images, your device, your control.</i>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

---

# 🎉 Project Introduction

> **PixelVault** is a lightweight, local-first image encryption vault built entirely in pure Python. Your images are securely stored on your device and never leave your control.

## Why PixelVault?

- 🔒 **Pure Python AES-256-GCM Encryption** -- No third-party crypto libraries needed, fully auditable
- 📦 **Zero External Dependencies** -- Only Python 3.8+ standard library required, no `pip install` needed
- 💻 **Dual Interface** -- Beautiful terminal TUI + built-in Web UI, switch freely
- 🏷️ **Smart Tag Organization** -- 8 preset categories, fuzzy search, quick access
- 🖼️ **Wide Format Support** -- PNG, JPEG, GIF, BMP, WebP, TIFF, ICO, SVG
- 🌍 **Cross-Platform** -- Windows, macOS, Linux

## Project Structure

```
PixelVault/
├── pixelvault.py          # CLI/TUI entry point
├── pixelvault-web.py      # Web UI entry point
├── src/
│   ├── __init__.py        # Package init
│   ├── crypto.py          # AES-256-GCM encryption engine (pure Python)
│   ├── vault.py           # Vault storage manager
│   ├── image_processor.py # Image processing utilities (metadata, thumbnails)
│   ├── password.py        # Password strength checker
│   ├── tui.py             # Terminal User Interface
│   └── web.py             # Web UI server
├── tests/
│   └── test_pixelvault.py # 31 unit tests
├── .gitignore
└── README.md
```

---

# ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔐 **AES-256-GCM Encryption** | Pure Python implementation from scratch, PBKDF2 key derivation (600K iterations), no external crypto libraries |
| 🏷️ **Smart Tag System** | 8 preset categories: Documents, Credentials, Screenshots, Photos, Private, Work, Favorites, Other |
| 🔍 **Fuzzy Search** | Fuzzy matching across names and tags for quick image lookup |
| 💪 **Password Strength Meter** | Real-time password strength evaluation (0-100 score) with detailed feedback |
| 📥 **Batch Import/Export** | Bulk import images and bulk export decrypted files |
| 🔑 **Master Password Change** | Automatic full re-encryption of all files when changing the master password |
| 🎨 **Beautiful TUI** | ANSI color-based terminal interface, clean and elegant |
| 🌐 **Built-in Web UI** | Web interface powered by `http.server`, no extra dependencies, browser-ready |
| 🖼️ **Multi-Format Support** | PNG, JPEG, GIF, BMP, WebP, TIFF, ICO, SVG |
| 📊 **Metadata Extraction** | Auto-extract image dimensions, format, file size, SHA-256 hash |
| 🖼️ **Thumbnail Generation** | Auto-generate thumbnails for quick preview in lists |
| 📈 **Statistics Dashboard** | Vault usage statistics and storage analysis |
| 💻 **Cross-Platform** | Full support for Windows, macOS, Linux |

---

# 🚀 Quick Start

## Requirements

> **Only Python 3.8+** -- No pip install, no third-party libraries!

Check your Python version:

```bash
python --version
# or
python3 --version
```

## Installation

```bash
# Clone the project
git clone https://github.com/your-username/PixelVault.git
cd PixelVault
```

> That's it! No `pip install`, no virtual environment needed. Ready to use out of the box.

## Three Steps to Get Started

### Step 1: Launch the Program

```bash
python pixelvault.py
```

### Step 2: Create a Vault

On first run, you'll be guided to create a new vault:

```
╔══════════════════════════════════════════════════╗
║   🔒 PixelVault - Image Encryption Vault         ║
║   Lightweight Local-First Image Encryption Vault  ║
╚══════════════════════════════════════════════════╝

[1] Create new vault
[2] Open existing vault
[3] Exit
```

### Step 3: Import Images

After creating a vault, import images for encrypted storage:

```
Select an action:
[1] Import images
[2] Export images
[3] View image list
[4] Search images
[5] Vault statistics
[6] Change master password
[7] Lock vault
```

---

# 📖 Detailed Usage Guide

## CLI Mode

```bash
# Interactive TUI mode (recommended)
python pixelvault.py

# Create a new vault
python pixelvault.py create

# Unlock an existing vault
python pixelvault.py unlock

# Import images (with tags)
python pixelvault.py import <vault_path> <image_file> [tags...]

# Export images
python pixelvault.py export <vault_path> <image_id> <output_path>
```

## Web UI Mode

```bash
# Start the Web UI server
python pixelvault-web.py --vault <vault_path> --password <master_password>

# Custom host and port
python pixelvault-web.py --vault <vault_path> --password <master_password> --host 0.0.0.0 --port 9090

# Do not auto-open browser
python pixelvault-web.py --vault <vault_path> --password <master_password> --no-browser
```

After starting, visit `http://localhost:8420` in your browser to manage your vault via the Web UI.

## TUI Interactive Mode Features

### 📥 Import Images

- Single file and batch import support
- Auto-detect image format
- Auto-extract metadata (dimensions, format, size, hash)
- Auto-generate thumbnails
- Support for custom tags

### 📤 Export Images

- Export by exact image ID
- Auto-decrypt and restore original files
- Batch export support

### 🔍 Search Images

- Fuzzy search by name
- Filter by tags
- Filter by category

### 📊 Vault Statistics

- Total image count
- Storage space analysis
- Category distribution overview
- Recent import history

### 🔑 Change Master Password

- Real-time password strength detection
- Automatic full re-encryption after password change
- Seamless and secure data migration

## Password Strength Levels

| Level | Score | Description |
|-------|-------|-------------|
| 🔴 Very Weak | 0-20 | Extremely insecure, easily crackable |
| 🟠 Weak | 21-40 | Insufficient security, needs improvement |
| 🟡 Fair | 41-60 | Basic security, room for improvement |
| 🔵 Strong | 61-80 | Good security |
| 🟢 Very Strong | 81-100 | Excellent security |

Password strength evaluation criteria:
- Length (12+ characters recommended)
- Mixed uppercase and lowercase letters
- Number inclusion
- Special character inclusion
- Common password detection
- Keyboard pattern detection
- Character diversity

## Supported Image Formats

| Format | Extensions | Description |
|--------|-----------|-------------|
| PNG | `.png` | Portable Network Graphics |
| JPEG | `.jpg` `.jpeg` | Joint Photographic Experts Group |
| GIF | `.gif` | Graphics Interchange Format |
| BMP | `.bmp` | Bitmap |
| WebP | `.webp` | Google modern image format |
| TIFF | `.tiff` `.tif` | Tagged Image File Format |
| ICO | `.ico` | Icon format |
| SVG | `.svg` | Scalable Vector Graphics |

---

# 💡 Design Philosophy & Roadmap

## Design Philosophy

### 🔒 Security First

- **AES-256-GCM**: One of the most secure symmetric encryption algorithms available, providing both confidentiality and integrity
- **PBKDF2 Key Derivation**: 600,000 iterations, effectively resisting brute-force attacks
- **Local-First**: All data is stored on your local device, never passing through any third-party server
- **Zero Network Communication**: The program makes no network requests, runs completely offline

### 🪶 Lightweight by Design

- **Zero External Dependencies**: The entire project uses only the Python standard library
- **Pure Python Crypto**: AES-256-GCM implemented entirely from scratch, no dependency on `pycryptodome` or similar libraries
- **Ready to Use**: No installation steps, download and run

### 🎨 User Experience

- **Dual Interface**: TUI for terminal users, Web UI for graphical interface users
- **Smart Tags**: Preset categories + custom tags for flexible organization
- **Real-Time Feedback**: Password strength, operation progress, and statistics at a glance

## Technical Architecture

```
┌─────────────────────────────────────────────┐
│                Presentation Layer             │
│         ┌──────────┐  ┌──────────┐          │
│         │   TUI    │  │  Web UI  │          │
│         └────┬─────┘  └────┬─────┘          │
├──────────────┼─────────────┼────────────────┤
│              │     Business Logic Layer       │
│         ┌────┴─────────────┴────┐            │
│         │     VaultManager      │            │
│         └────┬─────────────┬────┘            │
├──────────────┼─────────────┼────────────────┤
│              │      Service Layer             │
│    ┌─────────┴──┐  ┌───────┴────────┐       │
│    │CryptoEngine│  │ImageProcessor  │       │
│    └────────────┘  └────────────────┘       │
│    ┌────────────┐  ┌────────────────┐       │
│    │PasswordChk │  │  HTTP Server   │       │
│    └────────────┘  └────────────────┘       │
├─────────────────────────────────────────────┤
│              Python Standard Library          │
└─────────────────────────────────────────────┘
```

## Roadmap

### v1.0.0 (Current Release) ✅

- [x] AES-256-GCM pure Python encryption engine
- [x] Vault creation and management
- [x] Image import/export
- [x] Smart tag system
- [x] Fuzzy search
- [x] Password strength checker
- [x] Batch operations
- [x] Master password change
- [x] TUI terminal interface
- [x] Web UI server
- [x] Image metadata extraction
- [x] Thumbnail generation
- [x] Statistics dashboard
- [x] 31 unit tests

### v1.1.0 (Planned)

- [ ] Image preview (embedded in TUI)
- [ ] Drag-and-drop import (Web UI)
- [ ] Vault backup and restore
- [ ] Import/export progress bars
- [ ] Image favorites

### v1.2.0 (Future)

- [ ] Multi-vault management
- [ ] Cross-vault image migration
- [ ] Auto-expiration cleanup
- [ ] CLI auto-completion
- [ ] Configuration file support

### v2.0.0 (Vision)

- [ ] End-to-end encrypted cloud sync
- [ ] Mobile-responsive Web UI
- [ ] Browser extension integration
- [ ] Two-factor authentication support

---

# 📦 Packaging & Deployment Guide

## Package as Executable with PyInstaller

### Install PyInstaller

```bash
pip install pyinstaller
```

### Package TUI Version

```bash
# Single-file mode
pyinstaller --onefile --name PixelVault pixelvault.py

# Directory mode (faster startup)
pyinstaller --onedir --name PixelVault pixelvault.py
```

### Package Web Version

```bash
pyinstaller --onefile --name PixelVault-Web pixelvault-web.py
```

### Packaging Options

```bash
# Add icon (Windows .ico / macOS .icns)
pyinstaller --onefile --icon=app.ico --name PixelVault pixelvault.py

# Add version info
pyinstaller --onefile --version-file=version.txt --name PixelVault pixelvault.py

# Hide console window (Windows GUI mode only)
pyinstaller --onefile --noconsole --name PixelVault pixelvault.py

# UPX compression (requires UPX installation)
pyinstaller --onefile --upx-dir=/path/to/upx --name PixelVault pixelvault.py
```

### Cross-Platform Packaging

| Platform | Command | Output |
|----------|---------|--------|
| Windows | `pyinstaller --onefile --name PixelVault.exe pixelvault.py` | `.exe` |
| macOS | `pyinstaller --onefile --name PixelVault pixelvault.py` | Executable |
| Linux | `pyinstaller --onefile --name PixelVault pixelvault.py` | ELF executable |

> **Note**: PyInstaller does not support cross-platform packaging. Run the build on the target platform.

## Package as Python App with zipapp

```bash
# Package the project as a .pyz file
python -m zipapp PixelVault/ -o PixelVault.pyz -m "pixelvault:main"

# Run it
python PixelVault.pyz
```

## Docker Deployment (Web UI)

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .

EXPOSE 8420

CMD ["python", "pixelvault-web.py", "--host", "0.0.0.0", "--port", "8420"]
```

```bash
# Build image
docker build -t pixelvault .

# Run container
docker run -d \
  -p 8420:8420 \
  -v ~/pixelvault-data:/app/data \
  pixelvault \
  --vault /app/data/myvault \
  --password "your-password"
```

## System Service Deployment (Linux)

### systemd Service

```ini
# /etc/systemd/system/pixelvault-web.service
[Unit]
Description=PixelVault Web UI
After=network.target

[Service]
Type=simple
User=pixelvault
WorkingDirectory=/opt/pixelvault
ExecStart=/usr/bin/python3 /opt/pixelvault/pixelvault-web.py \
  --vault /var/lib/pixelvault/vault \
  --password your-password \
  --host 127.0.0.1 \
  --port 8420
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable pixelvault-web
sudo systemctl start pixelvault-web
```

---

# 🤝 Contributing

We welcome and appreciate all forms of contributions! Whether it's filing bug reports, suggesting features, or submitting code directly.

## Contribution Workflow

1. **Fork** this repository
2. Create your feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add some amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Submit a **Pull Request**

## Development Setup

```bash
# Clone the repository
git clone https://github.com/your-username/PixelVault.git
cd PixelVault

# Run tests
python -m pytest tests/ -v

# Or run directly
python -m unittest tests.test_pixelvault -v
```

## Code Standards

- Follow PEP 8 coding conventions
- Add appropriate comments and docstrings
- Ensure all tests pass before submitting a PR
- New features should include corresponding unit tests

## Filing Issues

When filing an issue, please include:

- **Operating system** and **Python version**
- **Problem description** (detailed reproduction steps)
- **Expected behavior** and **actual behavior**
- **Error logs** (if applicable)
- **Screenshots** (if applicable)

---

# 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

```
MIT License

Copyright (c) 2024 PixelVault Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <b>PixelVault Team</b>
</p>
