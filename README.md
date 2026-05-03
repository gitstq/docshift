<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

<h1 id="简体中文" align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Dependencies-0-orange.svg" alt="Zero Dependencies" />
  <br /><br />
  DocShift
</h1>

<p align="center">
  轻量级、零依赖的文档格式转换引擎 —— 将一切转为 Markdown
</p>

---

## 🎉 项目介绍

**DocShift** 是一个轻量级、零外部依赖的 Python 文档格式转换引擎。它能够将 CSV、JSON、HTML、XML、YAML、INI、Log、Python 源代码、纯文本等多种格式智能转换为干净、结构化的 Markdown 文档。

专为 **LLM/RAG 管线**、**知识库构建** 和 **内容管理工作流** 而设计，DocShift 无需安装任何第三方包，仅依赖 Python 标准库即可运行。

### 🎯 适用场景

- 📚 **知识库构建**：将散落各处的配置文件、数据文件统一转为 Markdown，构建结构化知识库
- 🤖 **LLM/RAG 管线**：为 AI 模型提供高质量的 Markdown 输入，提升检索与生成效果
- 📝 **文档迁移**：从 HTML、XML 等格式迁移到 Markdown，适配现代文档工具链
- 🔍 **日志分析**：将日志文件转为带级别高亮的结构化 Markdown，便于审阅与归档
- 🏗️ **代码文档化**：基于 Python AST 提取结构化文档信息，自动生成 API 文档

---

## ✨ 核心特性

| 特性 | 描述 |
| --- | --- |
| 🔄 **10+ 格式转换器** | CSV、TSV、JSON、JSONL、HTML、XML、YAML、INI/CFG/Properties、Log、Python、TXT、Markdown |
| 📦 **零外部依赖** | 纯 Python 标准库实现，无需 `pip install` 任何第三方包 |
| ⚡ **并发批处理** | 基于 `ThreadPoolExecutor` 的多线程批量转换，支持自定义 Worker 数量 |
| 👀 **目录监听模式** | 自动监控目录变更，实时将新增/修改的文件转换为 Markdown |
| 🧩 **插件系统** | 通过继承 `BaseConverter` 轻松扩展自定义格式转换器 |
| 🧠 **智能 CSV 分隔符检测** | 自动识别逗号、分号、管道符、Tab 等分隔符 |
| 📊 **JSON 数组转表格** | 对象数组自动渲染为 Markdown 表格，原始类型数组转为列表 |
| 🌐 **HTML 结构化解析** | 解析表格、列表、标题、链接、图片、代码块等 HTML 元素 |
| 📋 **日志级别分析** | 自动统计各级别日志数量，使用 Emoji 指示器高亮显示 |
| 🐍 **Python AST 文档化** | 基于 AST 提取类、函数、导入、文档字符串等结构化信息 |
| 📐 **XML 层级转换** | 保留 XML 层级结构，统一子元素自动渲染为表格 |
| 🌍 **多编码支持** | 自动尝试 UTF-8、GBK、GB2312、Latin-1 等编码读取文件 |

---

## 🚀 快速开始

### 环境要求

- Python 3.9 及以上版本
- 无需安装任何第三方依赖

### 安装

```bash
# 克隆项目
git clone https://github.com/gitstq/docshift.git
cd docshift

# 安装（可选，也可直接使用源码运行）
pip install .
```

### 基本使用

```bash
# 转换单个文件，输出到终端
docshift convert data.csv

# 转换单个文件，保存到指定路径
docshift convert data.csv -o output.md

# 转换 JSON 文件
docshift convert config.json -o config.md

# 转换 HTML 文件
docshift convert page.html -o page.md

# 转换 Python 源代码
docshift convert app.py -o api-docs.md
```

### 批量转换

```bash
# 转换整个目录
docshift batch ./docs/ -o ./markdown/

# 转换多个文件
docshift batch data.csv config.json -o ./output/

# 仅转换 CSV 和 JSON 文件
docshift batch ./data/ -o ./output/ -e csv,json

# 指定并发 Worker 数量
docshift batch ./docs/ -o ./markdown/ -w 8

# 不递归子目录
docshift batch ./docs/ -o ./markdown/ --no-recursive
```

### 目录监听模式

```bash
# 监控目录，自动转换新增/修改的文件
docshift watch ./src/ -o ./wiki/

# 自定义监控间隔（秒）
docshift watch ./data/ -o ./docs/ --interval 5.0
```

### 其他命令

```bash
# 查看所有支持的文件格式
docshift list

# 查看文件信息
docshift info report.json

# 查看版本
docshift -v
```

---

## 📖 详细使用指南

### 📂 支持的文件格式

| 格式 | 扩展名 | 转换说明 |
| --- | --- | --- |
| CSV/TSV | `.csv` `.tsv` | 智能分隔符检测，转换为 Markdown 表格 |
| JSON | `.json` `.jsonl` | 对象转结构化文档，数组转表格/列表 |
| HTML | `.html` `.htm` `.xhtml` | 解析表格、列表、标题、链接等元素 |
| XML | `.xml` `.svg` `.rss` `.atom` | 保留层级结构，统一子元素转表格 |
| YAML | `.yaml` `.yml` | 轻量级解析器，支持嵌套结构和列表 |
| INI/Cfg | `.ini` `.cfg` `.conf` | 按节分组，键值对转表格 |
| Properties | `.properties` | Java 属性文件，键值对转表格 |
| Log | `.log` | 日志级别统计，带 Emoji 高亮 |
| Python | `.py` `.pyw` | AST 解析，提取类/函数/文档字符串 |
| 纯文本 | `.txt` `.text` | 智能检测是否为原始数据，自动包裹代码块 |
| Markdown | `.md` `.markdown` | 直通转换，添加元数据头 |

### 🔧 命令行参数详解

#### `convert` 命令

```bash
docshift convert <input> [选项]
```

| 参数 | 说明 |
| --- | --- |
| `input` | 输入文件路径 |
| `-o, --output` | 输出文件路径（默认输出到终端） |
| `--no-metadata` | 不在输出中包含元数据头 |
| `--no-lang-tag` | 不在代码块中添加语言标签 |

#### `batch` 命令

```bash
docshift batch <input...> [选项]
```

| 参数 | 说明 |
| --- | --- |
| `input` | 输入文件或目录路径（支持多个） |
| `-o, --output-dir` | 输出目录 |
| `--no-recursive` | 不搜索子目录 |
| `-e, --extensions` | 按扩展名过滤（逗号分隔，如 `csv,json`） |
| `-w, --workers` | 并发 Worker 数量（默认: 4） |
| `--no-metadata` | 不在输出中包含元数据头 |

#### `watch` 命令

```bash
docshift watch <input_dir> [选项]
```

| 参数 | 说明 |
| --- | --- |
| `input_dir` | 要监控的目录 |
| `-o, --output-dir` | 输出目录（必填） |
| `--interval` | 监控间隔秒数（默认: 2.0） |

### 🧩 插件开发

通过继承 `BaseConverter` 创建自定义转换器：

```python
from docshift.converters.base import BaseConverter, ConversionResult
from pathlib import Path

class MyCustomConverter(BaseConverter):
    """自定义格式转换器示例。"""

    def convert(self, file_path: Path) -> ConversionResult:
        content = self._read_file(file_path)
        md_content = self._build_metadata_header(file_path, format="Custom")
        # 在此实现你的转换逻辑
        md_content += f"```\n{content}\n```"

        return ConversionResult(
            success=True,
            content=md_content,
            source_path=str(file_path),
            source_format="custom",
        )

# 注册到引擎
from docshift.engine import DocShift

engine = DocShift()
engine.register_converter(".custom", MyCustomConverter())
result = engine.convert_file("example.custom", "output.md")
```

通过插件文件加载：

```python
# plugins/my_converter.py
from docshift.plugins import PluginManager
from docshift.converters.base import BaseConverter

class MyConverter(BaseConverter):
    def convert(self, file_path):
        # 实现转换逻辑
        ...

def register(manager: PluginManager):
    """插件注册入口函数。"""
    manager.register_class(".custom", MyConverter)
```

```python
# 使用插件管理器加载
from docshift.plugins import PluginManager

pm = PluginManager()
pm.load_plugin_file("plugins/my_converter.py")
pm.load_plugins_from_dir("plugins/")
```

### 🐍 Python API 使用

```python
from docshift.engine import DocShift

# 创建引擎实例
engine = DocShift(
    include_metadata=True,      # 包含元数据头
    code_block_language=True,   # 代码块添加语言标签
    max_workers=4,              # 批量转换并发数
    verbose=True,               # 显示详细输出
)

# 转换单个文件
result = engine.convert_file("data.csv", "output.md")
print(result.content)
print(f"转换耗时: {result.conversion_time:.3f}s")

# 批量转换目录
results = engine.convert_directory("./docs/", "./markdown/", recursive=True)

# 转换多个文件
results = engine.convert_files(["a.csv", "b.json", "c.html"], "./output/")

# 检查文件是否支持
DocShift.is_supported("data.csv")   # True
DocShift.is_supported("data.xyz")   # False

# 查看所有支持的格式
formats = DocShift.supported_formats()
```

---

## 💡 设计思路与迭代规划

### 🏛️ 设计理念

1. **零依赖优先**：核心功能完全基于 Python 标准库，确保在任何 Python 3.9+ 环境中开箱即用
2. **结构化输出**：不是简单的文本替换，而是理解源格式语义，生成结构化的 Markdown
3. **渐进增强**：核心功能保持简洁，通过插件系统支持扩展
4. **容错设计**：编码自动检测、分隔符智能识别、大文件截断保护，确保鲁棒性

### 📐 架构概览

```
docshift/
├── cli.py                    # 命令行接口
├── engine.py                 # 核心转换引擎
├── converters/
│   ├── base.py               # 转换器基类（BaseConverter + ConversionResult）
│   ├── csv_converter.py      # CSV/TSV 转换器
│   ├── json_converter.py     # JSON/JSONL 转换器
│   ├── html_converter.py     # HTML 转换器
│   ├── xml_converter.py      # XML/SVG/RSS 转换器
│   ├── yaml_converter.py     # YAML 转换器
│   ├── ini_converter.py      # INI/Cfg/Properties 转换器
│   ├── log_converter.py      # Log 转换器
│   ├── py_converter.py       # Python 源码转换器
│   ├── txt_converter.py      # 纯文本转换器
│   └── md_converter.py       # Markdown 直通转换器
└── plugins/
    └── __init__.py           # 插件管理器
```

### 🗺️ 迭代规划

- [x] v1.0 - 核心引擎与 10+ 格式转换器
- [x] v1.0 - CLI 命令行工具（convert / batch / watch / list / info）
- [x] v1.0 - 插件系统
- [ ] v1.1 - Markdown 模板自定义支持
- [ ] v1.1 - 配置文件（`.docshiftrc`）
- [ ] v1.2 - TOML / Markdown 表格增强
- [ ] v1.2 - 输出目录结构保持
- [ ] v2.0 - Web UI 管理界面
- [ ] v2.0 - REST API 服务模式

---

## 📦 打包与部署指南

### 使用 pip 安装

```bash
# 从源码安装
git clone https://github.com/gitstq/docshift.git
cd docshift
pip install .

# 开发模式安装（可编辑模式）
pip install -e .

# 安装开发依赖
pip install -e ".[dev]"
```

### 构建分发包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 构建产物位于 dist/ 目录
ls dist/
# docshift-1.0.0.tar.gz
# docshift-1.0.0-py3-none-any.whl
```

### 使用 PyPI 发布

```bash
# 安装 Twine
pip install twine

# 检查包
twine check dist/*

# 上传到 PyPI（Test）
twine upload --repository testpypi dist/*

# 上传到 PyPI（正式）
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir .

ENTRYPOINT ["docshift"]
```

```bash
# 构建镜像
docker build -t docshift:1.0.0 .

# 使用
docker run --rm -v $(pwd)/data:/data docshift:1.0.0 convert /data/input.csv -o /data/output.md
docker run --rm -v $(pwd)/docs:/docs docshift:1.0.0 batch /docs/ -o /docs/markdown/
```

### 运行测试

```bash
# 安装开发依赖
pip install pytest pytest-cov

# 运行测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ --cov=docshift --cov-report=term-missing
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、改进建议还是代码贡献。

### 如何贡献

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/my-new-feature`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送分支：`git push origin feature/my-new-feature`
5. 提交 **Pull Request**

### 开发规范

- 遵循 PEP 8 编码风格
- 为新功能编写对应的单元测试
- 保持零外部依赖的核心原则
- 继承 `BaseConverter` 实现新的转换器
- 更新相关文档

### 提交 Issue

- 使用清晰的标题描述问题
- 附上复现步骤和最小示例
- 提供运行环境信息（Python 版本、操作系统等）

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。

```
MIT License

Copyright (c) 2026 gitstq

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
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---
---

<h1 id="繁體中文" align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Dependencies-0-orange.svg" alt="Zero Dependencies" />
  <br /><br />
  DocShift
</h1>

<p align="center">
  輕量級、零依賴的文件格式轉換引擎 —— 將一切轉為 Markdown
</p>

---

## 🎉 專案介紹

**DocShift** 是一個輕量級、零外部依賴的 Python 文件格式轉換引擎。它能夠將 CSV、JSON、HTML、XML、YAML、INI、Log、Python 原始碼、純文字等多種格式智慧轉換為乾淨、結構化的 Markdown 文件。

專為 **LLM/RAG 管線**、**知識庫建構** 和 **內容管理工作流程** 而設計，DocShift 無需安裝任何第三方套件，僅依賴 Python 標準函式庫即可運行。

### 🎯 適用場景

- 📚 **知識庫建構**：將散落各處的設定檔、資料檔統一轉為 Markdown，建構結構化知識庫
- 🤖 **LLM/RAG 管線**：為 AI 模型提供高品質的 Markdown 輸入，提升檢索與生成效果
- 📝 **文件遷移**：從 HTML、XML 等格式遷移到 Markdown，適配現代文件工具鏈
- 🔍 **日誌分析**：將日誌檔案轉為帶級別高亮的結構化 Markdown，便於審閱與歸檔
- 🏗️ **程式碼文件化**：基於 Python AST 提取結構化文件資訊，自動生成 API 文件

---

## ✨ 核心特性

| 特性 | 描述 |
| --- | --- |
| 🔄 **10+ 格式轉換器** | CSV、TSV、JSON、JSONL、HTML、XML、YAML、INI/CFG/Properties、Log、Python、TXT、Markdown |
| 📦 **零外部依賴** | 純 Python 標準函式庫實作，無需 `pip install` 任何第三方套件 |
| ⚡ **並行批次處理** | 基於 `ThreadPoolExecutor` 的多執行緒批次轉換，支援自訂 Worker 數量 |
| 👀 **目錄監控模式** | 自動監控目錄變更，即時將新增/修改的檔案轉換為 Markdown |
| 🧩 **外掛系統** | 透過繼承 `BaseConverter` 輕鬆擴充自訂格式轉換器 |
| 🧠 **智慧 CSV 分隔符偵測** | 自動識別逗號、分號、管道符、Tab 等分隔符 |
| 📊 **JSON 陣列轉表格** | 物件陣列自動渲染為 Markdown 表格，原始型別陣列轉為列表 |
| 🌐 **HTML 結構化解析** | 解析表格、列表、標題、連結、圖片、程式碼區塊等 HTML 元素 |
| 📋 **日誌級別分析** | 自動統計各級別日誌數量，使用 Emoji 指示器高亮顯示 |
| 🐍 **Python AST 文件化** | 基於 AST 提取類別、函式、匯入、文件字串等結構化資訊 |
| 📐 **XML 階層轉換** | 保留 XML 階層結構，統一子元素自動渲染為表格 |
| 🌍 **多編碼支援** | 自動嘗試 UTF-8、GBK、GB2312、Latin-1 等編碼讀取檔案 |

---

## 🚀 快速開始

### 環境需求

- Python 3.9 及以上版本
- 無需安裝任何第三方依賴

### 安裝

```bash
# 複製專案
git clone https://github.com/gitstq/docshift.git
cd docshift

# 安裝（可選，也可直接使用原始碼運行）
pip install .
```

### 基本使用

```bash
# 轉換單一檔案，輸出到終端
docshift convert data.csv

# 轉換單一檔案，儲存到指定路徑
docshift convert data.csv -o output.md

# 轉換 JSON 檔案
docshift convert config.json -o config.md

# 轉換 HTML 檔案
docshift convert page.html -o page.md

# 轉換 Python 原始碼
docshift convert app.py -o api-docs.md
```

### 批次轉換

```bash
# 轉換整個目錄
docshift batch ./docs/ -o ./markdown/

# 轉換多個檔案
docshift batch data.csv config.json -o ./output/

# 僅轉換 CSV 和 JSON 檔案
docshift batch ./data/ -o ./output/ -e csv,json

# 指定並行 Worker 數量
docshift batch ./docs/ -o ./markdown/ -w 8

# 不遞迴子目錄
docshift batch ./docs/ -o ./markdown/ --no-recursive
```

### 目錄監控模式

```bash
# 監控目錄，自動轉換新增/修改的檔案
docshift watch ./src/ -o ./wiki/

# 自訂監控間隔（秒）
docshift watch ./data/ -o ./docs/ --interval 5.0
```

### 其他命令

```bash
# 查看所有支援的檔案格式
docshift list

# 查看檔案資訊
docshift info report.json

# 查看版本
docshift -v
```

---

## 📖 詳細使用指南

### 📂 支援的檔案格式

| 格式 | 副檔名 | 轉換說明 |
| --- | --- | --- |
| CSV/TSV | `.csv` `.tsv` | 智慧分隔符偵測，轉換為 Markdown 表格 |
| JSON | `.json` `.jsonl` | 物件轉結構化文件，陣列轉表格/列表 |
| HTML | `.html` `.htm` `.xhtml` | 解析表格、列表、標題、連結等元素 |
| XML | `.xml` `.svg` `.rss` `.atom` | 保留階層結構，統一子元素轉表格 |
| YAML | `.yaml` `.yml` | 輕量級解析器，支援巢狀結構和列表 |
| INI/Cfg | `.ini` `.cfg` `.conf` | 按節分組，鍵值對轉表格 |
| Properties | `.properties` | Java 屬性檔案，鍵值對轉表格 |
| Log | `.log` | 日誌級別統計，帶 Emoji 高亮 |
| Python | `.py` `.pyw` | AST 解析，提取類別/函式/文件字串 |
| 純文字 | `.txt` `.text` | 智慧偵測是否為原始資料，自動包裹程式碼區塊 |
| Markdown | `.md` `.markdown` | 直通轉換，添加元資料頭 |

### 🔧 命令列參數詳解

#### `convert` 命令

```bash
docshift convert <input> [選項]
```

| 參數 | 說明 |
| --- | --- |
| `input` | 輸入檔案路徑 |
| `-o, --output` | 輸出檔案路徑（預設輸出到終端） |
| `--no-metadata` | 不在輸出中包含元資料頭 |
| `--no-lang-tag` | 不在程式碼區塊中添加語言標籤 |

#### `batch` 命令

```bash
docshift batch <input...> [選項]
```

| 參數 | 說明 |
| --- | --- |
| `input` | 輸入檔案或目錄路徑（支援多個） |
| `-o, --output-dir` | 輸出目錄 |
| `--no-recursive` | 不搜尋子目錄 |
| `-e, --extensions` | 按副檔名過濾（逗號分隔，如 `csv,json`） |
| `-w, --workers` | 並行 Worker 數量（預設: 4） |
| `--no-metadata` | 不在輸出中包含元資料頭 |

#### `watch` 命令

```bash
docshift watch <input_dir> [選項]
```

| 參數 | 說明 |
| --- | --- |
| `input_dir` | 要監控的目錄 |
| `-o, --output-dir` | 輸出目錄（必填） |
| `--interval` | 監控間隔秒數（預設: 2.0） |

### 🧩 外掛開發

透過繼承 `BaseConverter` 建立自訂轉換器：

```python
from docshift.converters.base import BaseConverter, ConversionResult
from pathlib import Path

class MyCustomConverter(BaseConverter):
    """自訂格式轉換器範例。"""

    def convert(self, file_path: Path) -> ConversionResult:
        content = self._read_file(file_path)
        md_content = self._build_metadata_header(file_path, format="Custom")
        # 在此實作你的轉換邏輯
        md_content += f"```\n{content}\n```"

        return ConversionResult(
            success=True,
            content=md_content,
            source_path=str(file_path),
            source_format="custom",
        )

# 註冊到引擎
from docshift.engine import DocShift

engine = DocShift()
engine.register_converter(".custom", MyCustomConverter())
result = engine.convert_file("example.custom", "output.md")
```

透過外掛檔案載入：

```python
# plugins/my_converter.py
from docshift.plugins import PluginManager
from docshift.converters.base import BaseConverter

class MyConverter(BaseConverter):
    def convert(self, file_path):
        # 實作轉換邏輯
        ...

def register(manager: PluginManager):
    """外掛註冊進入點函式。"""
    manager.register_class(".custom", MyConverter)
```

```python
# 使用外掛管理器載入
from docshift.plugins import PluginManager

pm = PluginManager()
pm.load_plugin_file("plugins/my_converter.py")
pm.load_plugins_from_dir("plugins/")
```

### 🐍 Python API 使用

```python
from docshift.engine import DocShift

# 建立引擎實例
engine = DocShift(
    include_metadata=True,      # 包含元資料頭
    code_block_language=True,   # 程式碼區塊添加語言標籤
    max_workers=4,              # 批次轉換並行數
    verbose=True,               # 顯示詳細輸出
)

# 轉換單一檔案
result = engine.convert_file("data.csv", "output.md")
print(result.content)
print(f"轉換耗時: {result.conversion_time:.3f}s")

# 批次轉換目錄
results = engine.convert_directory("./docs/", "./markdown/", recursive=True)

# 轉換多個檔案
results = engine.convert_files(["a.csv", "b.json", "c.html"], "./output/")

# 檢查檔案是否支援
DocShift.is_supported("data.csv")   # True
DocShift.is_supported("data.xyz")   # False

# 查看所有支援的格式
formats = DocShift.supported_formats()
```

---

## 💡 設計思路與迭代規劃

### 🏛️ 設計理念

1. **零依賴優先**：核心功能完全基於 Python 標準函式庫，確保在任何 Python 3.9+ 環境中開箱即用
2. **結構化輸出**：不是簡單的文字替換，而是理解來源格式語義，生成結構化的 Markdown
3. **漸進增強**：核心功能保持簡潔，透過外掛系統支援擴充
4. **容錯設計**：編碼自動偵測、分隔符智慧識別、大檔案截斷保護，確保穩健性

### 📐 架構概覽

```
docshift/
├── cli.py                    # 命令列介面
├── engine.py                 # 核心轉換引擎
├── converters/
│   ├── base.py               # 轉換器基類（BaseConverter + ConversionResult）
│   ├── csv_converter.py      # CSV/TSV 轉換器
│   ├── json_converter.py     # JSON/JSONL 轉換器
│   ├── html_converter.py     # HTML 轉換器
│   ├── xml_converter.py      # XML/SVG/RSS 轉換器
│   ├── yaml_converter.py     # YAML 轉換器
│   ├── ini_converter.py      # INI/Cfg/Properties 轉換器
│   ├── log_converter.py      # Log 轉換器
│   ├── py_converter.py       # Python 原始碼轉換器
│   ├── txt_converter.py      # 純文字轉換器
│   └── md_converter.py       # Markdown 直通轉換器
└── plugins/
    └── __init__.py           # 外掛管理器
```

### 🗺️ 迭代規劃

- [x] v1.0 - 核心引擎與 10+ 格式轉換器
- [x] v1.0 - CLI 命令列工具（convert / batch / watch / list / info）
- [x] v1.0 - 外掛系統
- [ ] v1.1 - Markdown 模板自訂支援
- [ ] v1.1 - 設定檔（`.docshiftrc`）
- [ ] v1.2 - TOML / Markdown 表格增強
- [ ] v1.2 - 輸出目錄結構保持
- [ ] v2.0 - Web UI 管理介面
- [ ] v2.0 - REST API 服務模式

---

## 📦 打包與部署指南

### 使用 pip 安裝

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/docshift.git
cd docshift
pip install .

# 開發模式安裝（可編輯模式）
pip install -e .

# 安裝開發依賴
pip install -e ".[dev]"
```

### 建構分發套件

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 建構產物位於 dist/ 目錄
ls dist/
# docshift-1.0.0.tar.gz
# docshift-1.0.0-py3-none-any.whl
```

### 使用 PyPI 發佈

```bash
# 安裝 Twine
pip install twine

# 檢查套件
twine check dist/*

# 上傳到 PyPI（測試）
twine upload --repository testpypi dist/*

# 上傳到 PyPI（正式）
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir .

ENTRYPOINT ["docshift"]
```

```bash
# 建構映像檔
docker build -t docshift:1.0.0 .

# 使用
docker run --rm -v $(pwd)/data:/data docshift:1.0.0 convert /data/input.csv -o /data/output.md
docker run --rm -v $(pwd)/docs:/docs docshift:1.0.0 batch /docs/ -o /docs/markdown/
```

### 執行測試

```bash
# 安裝開發依賴
pip install pytest pytest-cov

# 執行測試
pytest tests/ -v

# 執行測試並生成覆蓋率報告
pytest tests/ --cov=docshift --cov-report=term-missing
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 回報、改進建議還是程式碼貢獻。

### 如何貢獻

1. **Fork** 本儲存庫
2. 建立特性分支：`git checkout -b feature/my-new-feature`
3. 提交變更：`git commit -m 'Add some feature'`
4. 推送分支：`git push origin feature/my-new-feature`
5. 提交 **Pull Request**

### 開發規範

- 遵循 PEP 8 編碼風格
- 為新功能撰寫對應的單元測試
- 保持零外部依賴的核心原則
- 繼承 `BaseConverter` 實作新的轉換器
- 更新相關文件

### 提交 Issue

- 使用清晰的標題描述問題
- 附上重現步驟和最小範例
- 提供執行環境資訊（Python 版本、作業系統等）

---

## 📄 開源協議

本專案基於 [MIT License](./LICENSE) 開源。

```
MIT License

Copyright (c) 2026 gitstq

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
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---
---

<h1 id="english" align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Dependencies-0-orange.svg" alt="Zero Dependencies" />
  <br /><br />
  DocShift
</h1>

<p align="center">
  A lightweight, zero-dependency document format conversion engine — convert anything to Markdown
</p>

---

## 🎉 Project Introduction

**DocShift** is a lightweight, zero-dependency Python document format conversion engine. It intelligently converts CSV, JSON, HTML, XML, YAML, INI, Log, Python source code, plain text, and more into clean, structured Markdown documents.

Designed for **LLM/RAG pipelines**, **knowledge base construction**, and **content management workflows**, DocShift requires no third-party packages and runs entirely on the Python standard library.

### 🎯 Use Cases

- 📚 **Knowledge Base Construction**: Convert scattered config and data files into unified Markdown for structured knowledge bases
- 🤖 **LLM/RAG Pipelines**: Provide high-quality Markdown input to AI models for improved retrieval and generation
- 📝 **Document Migration**: Migrate from HTML, XML, and other formats to Markdown for modern documentation toolchains
- 🔍 **Log Analysis**: Convert log files into structured Markdown with level highlighting for review and archival
- 🏗️ **Code Documentation**: Extract structured documentation from Python source code via AST analysis

---

## ✨ Core Features

| Feature | Description |
| --- | --- |
| 🔄 **10+ Format Converters** | CSV, TSV, JSON, JSONL, HTML, XML, YAML, INI/CFG/Properties, Log, Python, TXT, Markdown |
| 📦 **Zero External Dependencies** | Pure Python standard library — no `pip install` required for core functionality |
| ⚡ **Concurrent Batch Processing** | Multi-threaded batch conversion via `ThreadPoolExecutor` with configurable worker count |
| 👀 **Directory Watch Mode** | Automatically monitor directories and convert new/modified files in real time |
| 🧩 **Plugin System** | Easily extend with custom converters by inheriting from `BaseConverter` |
| 🧠 **Smart CSV Delimiter Detection** | Auto-detect comma, semicolon, pipe, tab, and other delimiters |
| 📊 **JSON Array-to-Table Conversion** | Object arrays render as Markdown tables; primitive arrays become lists |
| 🌐 **HTML Structured Parsing** | Parse tables, lists, headings, links, images, code blocks, and more |
| 📋 **Log Level Analysis** | Auto-count log levels with Emoji indicators for visual highlighting |
| 🐍 **Python AST Documentation** | Extract classes, functions, imports, and docstrings via AST analysis |
| 📐 **XML Hierarchy Conversion** | Preserve XML hierarchy; uniform child elements render as tables |
| 🌍 **Multi-Encoding Support** | Auto-detect UTF-8, GBK, GB2312, Latin-1, and other encodings |

---

## 🚀 Quick Start

### Requirements

- Python 3.9 or later
- No third-party dependencies required

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/docshift.git
cd docshift

# Install (optional — you can also run directly from source)
pip install .
```

### Basic Usage

```bash
# Convert a single file, output to stdout
docshift convert data.csv

# Convert a single file, save to a specific path
docshift convert data.csv -o output.md

# Convert a JSON file
docshift convert config.json -o config.md

# Convert an HTML file
docshift convert page.html -o page.md

# Convert Python source code
docshift convert app.py -o api-docs.md
```

### Batch Conversion

```bash
# Convert an entire directory
docshift batch ./docs/ -o ./markdown/

# Convert multiple files
docshift batch data.csv config.json -o ./output/

# Filter by CSV and JSON only
docshift batch ./data/ -o ./output/ -e csv,json

# Specify concurrent worker count
docshift batch ./docs/ -o ./markdown/ -w 8

# Do not recurse into subdirectories
docshift batch ./docs/ -o ./markdown/ --no-recursive
```

### Directory Watch Mode

```bash
# Watch a directory and auto-convert new/changed files
docshift watch ./src/ -o ./wiki/

# Custom watch interval (seconds)
docshift watch ./data/ -o ./docs/ --interval 5.0
```

### Other Commands

```bash
# List all supported file formats
docshift list

# Show file information
docshift info report.json

# Show version
docshift -v
```

---

## 📖 Detailed Usage Guide

### 📂 Supported File Formats

| Format | Extensions | Conversion Notes |
| --- | --- | --- |
| CSV/TSV | `.csv` `.tsv` | Smart delimiter detection, converts to Markdown tables |
| JSON | `.json` `.jsonl` | Objects to structured docs, arrays to tables/lists |
| HTML | `.html` `.htm` `.xhtml` | Parses tables, lists, headings, links, etc. |
| XML | `.xml` `.svg` `.rss` `.atom` | Preserves hierarchy, uniform children to tables |
| YAML | `.yaml` `.yml` | Lightweight parser, supports nesting and lists |
| INI/Cfg | `.ini` `.cfg` `.conf` | Groups by section, key-value pairs to tables |
| Properties | `.properties` | Java properties files, key-value pairs to tables |
| Log | `.log` | Log level statistics with Emoji highlighting |
| Python | `.py` `.pyw` | AST parsing, extracts classes/functions/docstrings |
| Plain Text | `.txt` `.text` | Smart raw data detection, auto-wraps in code blocks |
| Markdown | `.md` `.markdown` | Passthrough conversion with metadata header |

### 🔧 CLI Reference

#### `convert` Command

```bash
docshift convert <input> [options]
```

| Option | Description |
| --- | --- |
| `input` | Input file path |
| `-o, --output` | Output file path (default: stdout) |
| `--no-metadata` | Exclude metadata header from output |
| `--no-lang-tag` | Exclude language tags from code blocks |

#### `batch` Command

```bash
docshift batch <input...> [options]
```

| Option | Description |
| --- | --- |
| `input` | Input file(s) or directory path (supports multiple) |
| `-o, --output-dir` | Output directory |
| `--no-recursive` | Do not search subdirectories |
| `-e, --extensions` | Filter by extensions (comma-separated, e.g. `csv,json`) |
| `-w, --workers` | Number of concurrent workers (default: 4) |
| `--no-metadata` | Exclude metadata header from output |

#### `watch` Command

```bash
docshift watch <input_dir> [options]
```

| Option | Description |
| --- | --- |
| `input_dir` | Directory to watch |
| `-o, --output-dir` | Output directory (required) |
| `--interval` | Watch interval in seconds (default: 2.0) |

### 🧩 Plugin Development

Create custom converters by inheriting from `BaseConverter`:

```python
from docshift.converters.base import BaseConverter, ConversionResult
from pathlib import Path

class MyCustomConverter(BaseConverter):
    """Example custom format converter."""

    def convert(self, file_path: Path) -> ConversionResult:
        content = self._read_file(file_path)
        md_content = self._build_metadata_header(file_path, format="Custom")
        # Implement your conversion logic here
        md_content += f"```\n{content}\n```"

        return ConversionResult(
            success=True,
            content=md_content,
            source_path=str(file_path),
            source_format="custom",
        )

# Register with the engine
from docshift.engine import DocShift

engine = DocShift()
engine.register_converter(".custom", MyCustomConverter())
result = engine.convert_file("example.custom", "output.md")
```

Load via plugin files:

```python
# plugins/my_converter.py
from docshift.plugins import PluginManager
from docshift.converters.base import BaseConverter

class MyConverter(BaseConverter):
    def convert(self, file_path):
        # Implement conversion logic
        ...

def register(manager: PluginManager):
    """Plugin registration entry point."""
    manager.register_class(".custom", MyConverter)
```

```python
# Load using the plugin manager
from docshift.plugins import PluginManager

pm = PluginManager()
pm.load_plugin_file("plugins/my_converter.py")
pm.load_plugins_from_dir("plugins/")
```

### 🐍 Python API

```python
from docshift.engine import DocShift

# Create an engine instance
engine = DocShift(
    include_metadata=True,      # Include metadata header
    code_block_language=True,   # Add language tags to code blocks
    max_workers=4,              # Concurrent workers for batch conversion
    verbose=True,               # Enable verbose output
)

# Convert a single file
result = engine.convert_file("data.csv", "output.md")
print(result.content)
print(f"Conversion time: {result.conversion_time:.3f}s")

# Batch convert a directory
results = engine.convert_directory("./docs/", "./markdown/", recursive=True)

# Convert multiple files
results = engine.convert_files(["a.csv", "b.json", "c.html"], "./output/")

# Check if a file format is supported
DocShift.is_supported("data.csv")   # True
DocShift.is_supported("data.xyz")   # False

# List all supported formats
formats = DocShift.supported_formats()
```

---

## 💡 Design Philosophy & Roadmap

### 🏛️ Design Principles

1. **Zero Dependencies First**: Core functionality relies entirely on the Python standard library, ensuring it works out of the box on any Python 3.9+ environment
2. **Structured Output**: Not simple text replacement — understands source format semantics to generate structured Markdown
3. **Progressive Enhancement**: Core features remain minimal; extensibility is provided through the plugin system
4. **Fault Tolerance**: Auto encoding detection, smart delimiter recognition, large file truncation protection for robustness

### 📐 Architecture Overview

```
docshift/
├── cli.py                    # Command-line interface
├── engine.py                 # Core conversion engine
├── converters/
│   ├── base.py               # Base converter (BaseConverter + ConversionResult)
│   ├── csv_converter.py      # CSV/TSV converter
│   ├── json_converter.py     # JSON/JSONL converter
│   ├── html_converter.py     # HTML converter
│   ├── xml_converter.py      # XML/SVG/RSS converter
│   ├── yaml_converter.py     # YAML converter
│   ├── ini_converter.py      # INI/Cfg/Properties converter
│   ├── log_converter.py      # Log converter
│   ├── py_converter.py       # Python source code converter
│   ├── txt_converter.py      # Plain text converter
│   └── md_converter.py       # Markdown passthrough converter
└── plugins/
    └── __init__.py           # Plugin manager
```

### 🗺️ Roadmap

- [x] v1.0 - Core engine with 10+ format converters
- [x] v1.0 - CLI tool (convert / batch / watch / list / info)
- [x] v1.0 - Plugin system
- [ ] v1.1 - Custom Markdown template support
- [ ] v1.1 - Configuration file (`.docshiftrc`)
- [ ] v1.2 - TOML / enhanced Markdown table support
- [ ] v1.2 - Output directory structure preservation
- [ ] v2.0 - Web UI management interface
- [ ] v2.0 - REST API service mode

---

## 📦 Packaging & Deployment

### Install with pip

```bash
# Install from source
git clone https://github.com/gitstq/docshift.git
cd docshift
pip install .

# Editable install (development mode)
pip install -e .

# Install with dev dependencies
pip install -e ".[dev]"
```

### Build Distribution Packages

```bash
# Install build tools
pip install build

# Build sdist and wheel
python -m build

# Build artifacts are in the dist/ directory
ls dist/
# docshift-1.0.0.tar.gz
# docshift-1.0.0-py3-none-any.whl
```

### Publish to PyPI

```bash
# Install Twine
pip install twine

# Check the package
twine check dist/*

# Upload to TestPyPI
twine upload --repository testpypi dist/*

# Upload to PyPI (production)
twine upload dist/*
```

### Docker Deployment

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir .

ENTRYPOINT ["docshift"]
```

```bash
# Build the image
docker build -t docshift:1.0.0 .

# Usage
docker run --rm -v $(pwd)/data:/data docshift:1.0.0 convert /data/input.csv -o /data/output.md
docker run --rm -v $(pwd)/docs:/docs docshift:1.0.0 batch /docs/ -o /docs/markdown/
```

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# Run tests with coverage report
pytest tests/ --cov=docshift --cov-report=term-missing
```

---

## 🤝 Contributing

We welcome and appreciate all forms of contribution! Whether it's submitting bug reports, suggesting improvements, or contributing code.

### How to Contribute

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/my-new-feature`
3. Commit your changes: `git commit -m 'Add some feature'`
4. Push the branch: `git push origin feature/my-new-feature`
5. Submit a **Pull Request**

### Development Guidelines

- Follow PEP 8 coding style
- Write unit tests for new features
- Maintain the zero-dependency core principle
- Inherit from `BaseConverter` to implement new converters
- Update relevant documentation

### Submitting Issues

- Use a clear title to describe the issue
- Include reproduction steps and a minimal example
- Provide environment details (Python version, OS, etc.)

---

## 📄 License

This project is licensed under the [MIT License](./LICENSE).

```
MIT License

Copyright (c) 2026 gitstq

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
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```
