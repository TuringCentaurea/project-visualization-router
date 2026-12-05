# Project Visualization Router

一个可按需加载的 skill 集合入口，面向软件与数据/BI 项目的交接讲解。Agent 先读取路由 skill，再按任务筛选能力、检查本地状态、安装缺失项，最后读取并使用选中的子 skill。

核心目标是把项目解释做成可探索的产品：业务层易懂、机制层可操作、证据层可追溯，并把视觉质量列为交付验收条件。

## 从哪里开始

- **给 Agent：**读取根目录 [SKILL.md](SKILL.md)，无需一次加载整个仓库。
- **查候选：**运行 `python scripts/router.py find --capability data-lineage`。
- **看安装计划：**运行 `python scripts/router.py plan --ids layered-project-explainer visual-explainer --dest /path/to/project/.agents/skills`。
- **执行安装：**同样的参数改用 `install`，加 `--apply`。不加此参数只显示计划。
- **开始使用：**让 Agent 读取结果中的本地 `entrypoint`；脚本本身不会调用模型，也不会自动把内容注入上下文。

目录名和目标路径可以调整；需要 Python 3.10+。远程安装还需要访问 GitHub API 与 raw.githubusercontent.com。本项目的路由脚本不依赖第三方 Python 包。

## 获取与安装外层 skill

```text
git clone https://github.com/TuringCentaurea/project-visualization-router.git
```

从本仓库克隆或下载完整目录，保留下面的相对路径。将整个目录放入所用 Agent 的技能目录，名称为 `project-visualization-router`；如果宿主不支持自动发现 skill，直接让 Agent 读取该目录中的 `SKILL.md` 即可。

宿主使用独立安装器时，安装目标为此仓库根目录，而不是仅下载一个 `SKILL.md`。根目录的 catalog、scripts、bundled 和 references 都属于入口的必要资源。

## 固定目录

```text
project-visualization-router/
  SKILL.md                    Agent 的路由入口
  catalog.json                唯一的可安装技能目录，含固定来源版本
  agents/openai.yaml          可选宿主 UI 元数据
  scripts/router.py           检索、计划、按需安装和状态核对
  bundled/
    layered-project-explainer/  内置：三层讲解与视觉质量规范
    project-evidence-tracer/    内置：项目与数据来源证据追溯
  references/
    protocol.md               安装、复用、冲突和加载规则
    catalog-contract.md       新技能的固定字段与维护方式
    resources.md              案例、视频和工程工具，不自动安装
  tests/test_router.py        路由与安装行为检查
  .github/workflows/check.yml 自动运行本地行为检查
  LICENSE
```

## 当前集合

| 类别 | Skill ID | 来源 |
|---|---|---|
| 讲解规范 | `layered-project-explainer` | 本仓库内置 |
| 来源核对 | `project-evidence-tracer` | 本仓库内置 |
| HTML 交互讲解 | `visual-explainer` | nicobailon/visual-explainer |
| 产品视觉精修 | `impeccable` | pbakaus/impeccable |
| 短机制类比 | `blueprint` | intincrab/blueprint |
| 三维基础 | `threejs-fundamentals` | CloudAI-X/threejs-skills |
| 三维选择和控制 | `threejs-interaction` | 同上，依赖三维基础 |
| 三维动画 | `threejs-animation` | 同上，依赖三维基础 |
| React 三维场景 | `threejs-react-three-fiber` | 同上，依赖三维基础 |

例如：完整项目交接先选内置讲解规范；来源不清时加证据追溯；生成 HTML 时评估 Visual Explainer；已有页面的排版问题直接选 Impeccable；只有确实需要空间结构才选三维技能。

第三方内容按 catalog 中的 commit 下载，没有在此仓库整套转载。安装保留已有目录，记录来源和文件摘要；不会执行第三方脚本或自动安装它们的运行依赖。Node、浏览器等需求列在 catalog 的 `runtime` 中，使用前仍需按子 skill 检查。

## 验证

```text
python -m unittest discover -s tests -v
python scripts/router.py find --capability project-explanation
python scripts/router.py plan --ids threejs-interaction --dest ./demo-skills
```

默认测试不联网。使用临时目标目录可检验真实远程下载；`doctor` 会检查必要文件、来源记录以及安装后内容是否改变。远程下载成功不证明第三方运行环境或最终视觉效果已验证。

本项目提供技能发现和加载流程，不包含用户的私有聊天、账号路径、代码仓库、真实数据或业务算法。研究参考另见 [resources.md](references/resources.md)。
