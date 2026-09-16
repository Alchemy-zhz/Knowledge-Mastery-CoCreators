# Knowledge-Mastery-CoCreators

> 一个帮助学生从课程资料走向知识掌握的可复用 AI Agent Skill。

它不是“把课件压缩成摘要”的提示词，而是一套以通用 Agent Skill 为核心、通过 Adapter 接入不同 AI Agent 的学习工作流。项目不包含具体课程内容，只定义如何基于用户提供的资料完成理解、总结、检测、查漏补缺。

[Agent Skills Specification](https://agentskills.io/specification) · [架构说明](docs/architecture.md) · [安装指南](docs/installation.md) · [使用指南](docs/usage.md) · [适配状态](docs/adapters.md)

## ✨ Features

- **三阶段学习闭环**：自学掌握 → 总结复习 → 掌握检测。
- **真实性约束**：课程知识必须来自用户资料；补充知识和资料缺口必须明确标注。
- **知识体系构建**：整理概念、定义、公式、定理、条件、方法、例题、易错点和跨章节联系。
- **四级检测**：覆盖知识记忆、理解、应用和综合，不以“看过总结”代替“证明掌握”。
- **薄弱点回补**：错误定位到具体知识点，执行重新讲解 → 简化示例 → 再检测。
- **两种学习模式**：正常掌握与快速补学，区别在顺序和优先级，不删除核心解释。
- **跨 Agent 核心**：教学规则与安装路径、调用语法、平台配置彻底分离。
- **安全安装**：支持 dry-run、冲突检测、受管升级、备份卸载和 doctor。

## 🧠 How it works

```text
课程资料
   ↓
输入清单与读取能力检查
   ↓
知识提取
   ↓
知识体系
   ↓
自学掌握
   ↓
总结复习
   ↓
知识检测
   ↓
查漏补缺
   ↓
再次检测
```

核心 Skill 位于 `skill/knowledge-mastery-cocreators/`，是唯一教学规则源。Adapter 只声明平台如何安装、发现和调用，不复制完整 Skill。

## 📚 Learning workflow

### Phase 1: Self Study

帮助理解：

- 概念、定义、公式、定理与使用条件
- 方法、推导、例题与解题过程
- 易错点、易混淆知识与缺失条件
- 本章结构、前置知识和后续应用

### Phase 2: Review

形成课程全景：

- 全课程知识地图
- 核心知识、公式与定理
- 重点优先级与考前复习路线
- 易错点、易混淆知识和知识串联
- 掌握清单

### Phase 3: Assessment

按以下层次检测：

```text
记忆 → 理解 → 应用 → 综合
```

默认流程：

```text
出题 → 学生回答 → 批改 → 分析错误 → 定位薄弱知识 → 补学 → 再检测
```

## 📥 文件能力边界

本项目中的 Skill 规则支持处理：

- PDF
- PPT / PPTX
- DOC / DOCX
- Markdown
- TXT
- 粘贴文本或 OCR 提取文本
- 同一课程的多个文件

但必须区分：

| 能力 | 含义 |
| --- | --- |
| Skill 支持处理 | Core 中已有针对该资料类型的学习、提取和来源追踪规则 |
| Agent 实际可读取 | 当前宿主 Agent 确实拥有解析该文件的条件和工具 |

如果 Agent 无法读取某种格式，Skill 必须明确报告并请求文本、Markdown/TXT、OCR 或宿主工具转换。不得根据文件名猜测内容，也不得假装已经完成分析。

## 🚀 安装

当前支持从 GitHub 源码或生成的 ZIP 包安装。尚未发布到 PyPI、npm 或公共 Skill Registry，因此 README 不宣称 `npx`、`pip install` 等尚不存在的方式。

要求 Python 3.9+。

```bash
git clone https://github.com/Alchemy-zhz/Knowledge-Mastery-CoCreators.git
cd Knowledge-Mastery-CoCreators
```

安装到用户级 Agent Skill 目录：

```bash
python installer/install.py --target codex
python installer/install.py --target claude-code
python installer/install.py --target gemini-cli
python installer/install.py --target cursor
```

安装到项目级目录：

```bash
python installer/install.py --target codex --scope project --project .
python installer/install.py --target claude-code --scope project --project .
python installer/install.py --target gemini-cli --scope project --project .
python installer/install.py --target cursor --scope project --project .
```

通用手动安装：

```bash
python installer/install.py --target generic --dest /path/to/skills
```

Windows PowerShell：

```powershell
.\installer\install.ps1 --target codex
```

macOS / Linux：

```bash
sh installer/install.sh --target codex
```

## 🧪 安全预览、升级与卸载

只查看将要执行的操作：

```bash
python installer/install.py --target codex --dry-run
```

升级已有受管安装：

```bash
python installer/install.py --target codex --upgrade
```

卸载：

```bash
python installer/uninstall.py --target codex
```

卸载器只移动带本项目安装标记的目录，不会删除无关目录；旧版本会保留为时间戳备份。

环境检查：

```bash
python installer/doctor.py
python installer/doctor.py --target codex
```

## 🔌 Agent 兼容状态

状态定义：

- **Verified**：已在真实产品环境中测试。
- **Designed**：根据官方公开加载机制实现，但尚未在本仓库中完成真实产品运行验证。
- **Manual**：可通过通用方式手动加载。
- **Unsupported**：当前没有可靠方式。

| Agent | Adapter 状态 | 安装器行为 | 调用方式 |
| --- | --- | --- | --- |
| Generic | Manual | 测试覆盖 | 手动加载 `SKILL.md` |
| Codex | Designed | 测试覆盖 | `$knowledge-mastery-cocreators` 或自动匹配 |
| Claude Code | Designed | 测试覆盖 | `/knowledge-mastery-cocreators` 或自动匹配 |
| Gemini CLI | Designed | 测试覆盖 | 自动激活；`/skills list` 检查发现 |
| Cursor | Designed | 测试覆盖 | `/knowledge-mastery-cocreators` 或自动应用 |

当前没有将任何 Agent 运行时发现标记为 Verified。安装路径来自各平台官方公开机制；要升级为 Verified，需要真实 Agent 安装、发现、调用和输出测试。

详细说明见 [docs/adapters.md](docs/adapters.md)。

## 🎯 使用方法

推荐请求格式：

```text
使用 Knowledge-Mastery-CoCreators 帮我学习这门课。

课程名称：
章节/考试范围：
学习模式：正常掌握 / 快速补学
目标：
当前掌握程度：
期望输出：互动学习 / 完整复习指南 / 掌握检测

资料：
- ...
```

如果只说“马上考试、基础很差、帮我突击”，Skill 会进入快速补学模式。未说明时默认正常掌握模式。

互动检测默认先出题、等待回答，再批改和诊断。只有用户明确要求时，才直接提供答案。

完整示例见 [examples/sample-output.md](examples/sample-output.md)。

## 🗂️ 项目结构

```text
Knowledge-Mastery-CoCreators/
├── skill/knowledge-mastery-cocreators/
│   ├── SKILL.md
│   ├── workflows/
│   ├── templates/
│   └── references/
├── adapters/
│   ├── catalog.json
│   ├── generic/
│   ├── codex/
│   ├── claude-code/
│   ├── gemini-cli/
│   └── cursor/
├── installer/
│   ├── install.py
│   ├── uninstall.py
│   ├── doctor.py
│   ├── build-dist.py
│   ├── install.ps1
│   └── install.sh
├── tests/
├── examples/
├── docs/
├── VERSION
├── CHANGELOG.md
├── CONTRIBUTING.md
└── SECURITY.md
```

## ✅ 验证与发布包

运行仓库测试：

```bash
python -m unittest discover -s tests -v
```

检查 Skill、Adapter 和安装状态：

```bash
python installer/doctor.py --json
```

构建分发 ZIP：

```bash
python installer/build-dist.py
```

默认输出：

```text
dist/Knowledge-Mastery-CoCreators.zip
```

ZIP 包含核心 Skill、Adapter、安装器、文档、许可证和 `release-manifest.json`。

## 📄 License

[MIT](LICENSE)
