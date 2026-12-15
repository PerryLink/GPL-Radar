# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

**gpl-radar** 是一个 CLI 工具,用于检测代码中是否包含 GPL 协议污染的代码片段。核心功能是通过 Rolling Hash + Winnowing 算法,即使在变量名被修改的情况下,也能识别出与 GPL 代码库(如 Linux Kernel)高度相似的代码段。

**核心命令**: `scan-gpl <file_path>`

## 开发命令

```bash
# 安装依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 运行单个测试
pytest tests/test_exact_match.py
pytest tests/test_renamed_vars.py

# 生成指纹数据库
python scripts/generate_db.py

# 本地测试 CLI
scan-gpl ./test_file.py
```

## 核心架构

### 算法流程

1. **预处理**: 使用 Pygments 将代码转换为 Token 序列,忽略变量名、空格、注释,只保留结构特征
2. **K-Gram 切分**: 将 Token 序列切分为长度为 K 的滑动窗口
3. **Hash 计算**: 计算每个窗口的 Rolling Hash 值
4. **指纹比对**: 与预置的 GPL 高危指纹库进行 O(1) 比对
5. **风险评分**: 累加污染分数,超过阈值(--threshold,默认 0.8)时触发红色警报

### 关键模块职责

- **cli.py**: 使用 typer 定义 `scan-gpl` 命令入口
- **analyzer.py**: 核心算法实现
  - Token 提取(基于 Pygments Lexer)
  - Rolling Hash 计算
  - K-Gram 窗口生成
- **database.py**: 指纹库管理
  - 加载 `src/gpl_radar/data/linux_kernel_hashes.pkl` 与 `metadata.json`
  - 数据库缺失/为空时抛出明确错误,CLI 非 0 退出
  - 提供 O(1) Hash 查询接口
- **reporter.py**: 使用 Rich 库渲染终端警报
  - 红色高危面板
  - 显示匹配的代码段、行号、疑似来源

### 数据库策略

MVP 阶段采用"精简样本库"策略:
- 只选取 Linux Kernel 中被引用的核心文件（清单见 `scripts/kernel_files.txt`，当前基于 v5.4）
- 包括:调度器、USB 驱动核心、内存管理核心等
- 通过 `scripts/generate_db.py` 预生成 Hash 指纹存储为二进制文件与紧凑元数据
- Token 指纹使用 `blake2b` 确定性哈希，不使用 Python 进程随机化的 `hash()`

### 核心依赖

- **typer**: CLI 框架
- **rich**: 终端 UI 渲染
- **pygments**: 代码词法分析
- **datasketch**: MinHash/Bloom Filter 实现(可选,或自行实现)

## 技术要点

### 抗干扰设计

不能使用纯文本比对,因为 AI 可能修改变量名。必须基于代码结构特征(Token 序列)进行比对。

### 性能目标

- 单文件扫描时间: <10ms
- 指纹库加载: 启动时一次性加载到内存
- Hash 查询: O(1) 时间复杂度

### MVP 范围(v0.1.0)

**Must-Have**:
- 内置 Linux Kernel 核心代码指纹库
- 支持扫描单个 Python/C/JS 文件
- 相似度达到 `--threshold`（默认 0.8）时输出红色警报及源码真实行号

**暂不实现**:
- 扫描整个文件夹/Git 仓库
- 用户自定义代码库
- IDE 插件
