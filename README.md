<div align="center">

# 🛡️ GPL Radar
[![Gitee](https://img.shields.io/badge/Gitee-mirror-c71d23?logo=gitee)](https://gitee.com/perrylink/gpl-radar)

**A CLI tool to detect GPL license contamination in your code**

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

[English](#english) | [中文](#中文)

</div>

---

<a name="english"></a>
## 🌟 Overview

GPL Radar is a powerful CLI tool designed to detect potential GPL license contamination in your codebase. It uses rolling hashes over structural token k-grams to identify code similarities even when variable names have been modified.

### ✨ Key Features

- **🎯 High Precision Detection**: rolling hashes over structural token k-grams identify code similarity even with renamed variables
- **⚡ Fast Scanning**: Single file scan time < 10ms
- **📊 Rich Reporting**: Colorful terminal output with risk scores and matched code snippets
- **🔍 Pre-built Database**: Built-in fingerprint database of Linux Kernel core code
- **🛠️ Multi-language Support**: Python, C, JavaScript file scanning

### 🚀 Quick Start

#### Installation

```bash
# Clone the repository
git clone https://github.com/PerryLink/gpl-radar.git
cd gpl-radar

# Install in development mode
pip install -e ".[dev]"
```

#### Usage

```bash
# Scan a single file
scan-gpl ./your_file.py

# Report every match whose similarity reaches 0.6 instead of the default 0.8
scan-gpl ./your_file.py --threshold 0.6

# Example output (matches include real source line numbers):
# ⚠️  GPL CONTAMINATION DETECTED
# 相似度: 100.0%
# 匹配的 Hash 数量: 19/19
# 文件: tests/fixtures/structural_sample.c
# 匹配的代码段:
#   - 行 3-5 (疑似来源: kernel/sched/core.c 行 6992-6997)
```

#### Fingerprint database

A pre-built fingerprint database generated from the Linux Kernel **v5.4** files
listed in [`scripts/kernel_files.txt`](scripts/kernel_files.txt) is bundled at
`src/gpl_radar/data/` (`.pkl` hashes + compact `metadata.json`). If the
database is missing, empty, or corrupt, the CLI exits with a non-zero status
instead of reporting a clean scan.

To regenerate it (requires network access and `requests`, which is in the
`dev` extras):

```bash
python scripts/generate_db.py
# If direct GitHub access is slow, use a mirror prefix:
python scripts/generate_db.py --proxy-prefix https://gh-proxy.com/
```

Only structural token hashes and source line metadata are stored; kernel source
code itself is not included in this repository.

**Database provenance and licence.** The bundled fingerprint database is derived from
Linux Kernel v5.4, which is distributed under GPL-2.0. The data carries its own
GPL-2.0 notice (`src/gpl_radar/data/COPYING`) and attribution (`NOTICE.md`); the
Python source and documentation remain Apache-2.0 (see `LICENSE`). Review GPL-2.0
obligations before redistributing this repository or a built package as a whole.

### 📁 Project Structure

```
gpl-radar/
├── src/gpl_radar/           # Main source code
│   ├── cli.py              # CLI entry point
│   ├── analyzer.py         # Core algorithm implementation
│   ├── database.py         # Fingerprint database management
│   ├── models.py           # Data models
│   └── reporter.py         # Terminal output formatting
├── tests/                   # Test suite
│   ├── test_exact_match.py
│   └── test_renamed_vars.py
├── scripts/                 # Utility scripts
│   └── generate_db.py      # Database generation
├── src/gpl_radar/data/      # Bundled fingerprint database
│   ├── linux_kernel_hashes.pkl
│   └── metadata.json
├── pyproject.toml          # Project configuration
├── README.md               # This file
├── LICENSE                 # Apache 2.0 License
└── CONTRIBUTING.md         # Contribution guidelines
```

### 🛠️ Tech Stack

- **CLI Framework**: [Typer](https://typer.tiangolo.com/) - Modern CLI framework
- **Terminal UI**: [Rich](https://rich.readthedocs.io/) - Beautiful terminal formatting
- **Code Analysis**: [Pygments](https://pygments.org/) - Syntax highlighting and tokenization
- **Testing**: [Pytest](https://pytest.org/) - Testing framework
- **Code Style**: [Black](https://github.com/psf/black) - Code formatter

---

<a name="中文"></a>
## 🌟 项目概述

GPL Radar 是一个强大的 CLI 工具，用于检测代码中潜在的 GPL 协议污染。它使用基于结构 Token k-gram 的滚动哈希来识别代码相似性，即使在变量名被修改的情况下也能有效工作。

### ✨ 核心特性

- **🎯 高精度检测**: 基于结构 Token k-gram 的滚动哈希，即使变量被重命名也能识别代码相似性
- **⚡ 极速扫描**: 单文件扫描时间 < 10ms
- **📊 丰富的报告**: 彩色终端输出，包含风险分数和匹配的代码片段
- **🔍 预置数据库**: 内置 Linux Kernel 核心代码指纹库
- **🛠️ 多语言支持**: Python、C、JavaScript 文件扫描

### 🚀 快速开始

#### 安装

```bash
# 克隆仓库
git clone https://github.com/PerryLink/gpl-radar.git
cd gpl-radar

# 以开发模式安装
pip install -e ".[dev]"
```

#### 使用

```bash
# 扫描单个文件
scan-gpl ./your_file.py

# 自定义阈值（默认 0.8）
scan-gpl ./your_file.py --threshold 0.6

# 示例输出（匹配会给出源码真实行号）:
# ⚠️  GPL CONTAMINATION DETECTED
# 相似度: 100.0%
# 匹配的 Hash 数量: 19/19
# 匹配的代码段:
#   - 行 3-5 (疑似来源: kernel/sched/core.c 行 6992-6997)
```

#### 指纹数据库

仓库随包提供基于 Linux Kernel **v5.4**（文件清单见
[`scripts/kernel_files.txt`](scripts/kernel_files.txt)）预生成的指纹库，位于
`src/gpl_radar/data/`（`.pkl` 哈希集合 + 紧凑 `metadata.json`）。指纹库缺失、
为空或损坏时，CLI 会以非 0 退出码报错，而不会报告“未检测到 GPL 污染”。

重新生成（需要联网并安装 `requests`，已在 `dev` extras 中）：

```bash
python scripts/generate_db.py
# 直连 GitHub 较慢时可使用镜像前缀：
python scripts/generate_db.py --proxy-prefix https://gh-proxy.com/
```

仓库只保存结构 Token 指纹与源码行号元数据，不包含 Linux Kernel 源码本身。

**指纹库来源与许可。** 随包指纹库派生自 Linux Kernel v5.4（GPL-2.0）。数据部分
附带 GPL-2.0 许可文本（`src/gpl_radar/data/COPYING`）与署名说明（`NOTICE.md`）；
Python 源码与文档仍为 Apache-2.0（见 `LICENSE`）。整体再分发前请核对 GPL-2.0 义务。

### 📁 项目结构

```
gpl-radar/
├── src/gpl_radar/           # 主源代码
│   ├── cli.py              # CLI 入口
│   ├── analyzer.py         # 核心算法实现
│   ├── database.py         # 指纹数据库管理
│   ├── models.py           # 数据模型
│   └── reporter.py         # 终端输出格式化
├── tests/                   # 测试套件
│   ├── test_exact_match.py
│   └── test_renamed_vars.py
├── scripts/                 # 实用脚本
│   └── generate_db.py      # 数据库生成
├── src/gpl_radar/data/      # 随包指纹数据库
│   ├── linux_kernel_hashes.pkl
│   └── metadata.json
├── pyproject.toml          # 项目配置
├── README.md               # 本文件
├── LICENSE                 # Apache 2.0 许可证
└── CONTRIBUTING.md         # 贡献指南
```

### 🛠️ 技术栈

- **CLI 框架**: [Typer](https://typer.tiangolo.com/) - 现代 CLI 框架
- **终端 UI**: [Rich](https://rich.readthedocs.io/) - 美观的终端格式化
- **代码分析**: [Pygments](https://pygments.org/) - 语法高亮和词法分析
- **测试**: [Pytest](https://pytest.org/) - 测试框架
- **代码风格**: [Black](https://github.com/psf/black) - 代码格式化

---

## 📄 许可证

本项目采用 [Apache License 2.0](LICENSE) 许可证。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详细信息。

---

<div align="center">

**Made with ❤️ by [PerryLink](https://github.com/PerryLink)**

</div>
