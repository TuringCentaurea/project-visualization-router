---
name: project-visualization-router
description: Select, locate, and optionally install the smallest useful set of skills for polished, layered explanations of software and data/BI projects. Use when an agent needs to route a project explanation, source-tracing, UI refinement, or 3D mechanism task to specialist skills; not for unrelated SQL execution or ordinary KPI reporting.
---

# Project Visualization Router

这是一个集合型 skill。先根据任务读索引，选择必要能力；再定位或安装所选子 skill，读取其 `SKILL.md` 并应用到项目。**索引不是需要全部加载的指令，参考作品也不是可安装 skill。**

本 skill 所在目录记为 `ROUTER_DIR`；所有相对路径均以该目录为基准，脚本不依赖调用时的工作目录。读取 [catalog.json](catalog.json) 的精简描述即可完成初步选择。

## 根据任务选择最小组合

| 当前任务 | 首先考虑 | 条件性补充 |
|---|---|---|
| 为软件或 BI 项目做交接讲解 | `layered-project-explainer` | 缺少来源事实时先加 `project-evidence-tracer`；生成 HTML 时考虑 `visual-explainer` |
| 打磨已有界面的视觉、文字和层级 | `impeccable` | 不自动加入三维或血缘分析 |
| 解释一个缓存、队列或类似短机制 | `blueprint` | 需要整体项目交接时再加本地分层规范 |
| 三维拆解、旋转、点击和动画 | `threejs-fundamentals` | 点击加 `threejs-interaction`，时间变化加 `threejs-animation`，React 实现加 `threejs-react-three-fiber` |
| 查图表、SQL、组件或 API 的实际来源 | `project-evidence-tracer` | 事实核对后再按要求生成讲解 |

这些是路由建议，不是必须采用的技术栈。优先遵循用户指定方案和项目既有约定。Visual Explainer 与 Blueprint 是常见替代选择，不默认同时安装。UI 精修也不意味着必须重新制作整个项目。

## 可预测的执行流程

1. 从任务识别目标、受众、交付形式、现有技术栈和缺失能力。只在缺失信息改变决策时询问。
2. 查看 catalog 的 `capabilities`、`use_when`、`avoid_when`、`runtime` 和 `depends_on`；或运行下面的只读检索。关键词检索只产生候选，最终语义选择由 Agent 判断。
3. 输出简短选择理由。用 `plan` 检查本地目录，得到按依赖排序的安装清单、状态和精确入口路径。
4. 已存在且完整的 skill 优先读取。`present-unmanaged` 表示本地版本没有本路由器的来源记录；读取后判断适用性，不覆盖它。`conflict` 或 `incomplete` 要先解决，不能静默重装。
5. 缺失时，在用户任务与当前环境允许安装的范围内执行 `install --apply`；授权已充分时不重复请求确认。安装只复制所选 skill 及明确依赖，不运行其中程序、不安装 npm/Python 依赖、不自动改变宿主配置。
6. 再读 `plan` 返回的本地 `entrypoint`，然后只加载该子 skill 当下需要的参考文件。下载完成不等于指令已经加载，也不等于运行环境已就绪。
7. 按选定 skills 完成实际任务，遵循宿主权限和用户要求。交付时说明所用组合、来源版本、实际检查结果与尚缺的运行条件。

```text
python ROUTER_DIR/scripts/router.py find --capability data-lineage
python ROUTER_DIR/scripts/router.py find --query "3d interaction"
python ROUTER_DIR/scripts/router.py plan --ids layered-project-explainer visual-explainer --dest PROJECT/.agents/skills
python ROUTER_DIR/scripts/router.py install --ids layered-project-explainer visual-explainer --dest PROJECT/.agents/skills --apply
python ROUTER_DIR/scripts/router.py doctor --ids layered-project-explainer visual-explainer --dest PROJECT/.agents/skills
```

`ROUTER_DIR` 和 `PROJECT` 是说明性占位符；实际执行必须替换成真实路径。`find`、`plan`、`doctor` 不联网、不写文件；`install` 不带 `--apply` 也只输出计划。细节见 [安装与状态协议](references/protocol.md)。

## 讲解产品的质量约束

完整交接采用相连的业务层、机制层和证据层，保留同一选中对象、参数与追踪路径。运营先理解意义，分析/开发继续查看计算，工程人员追到真实实现。视觉质量需要实际渲染与交互核验，不能由 stars 或代码通过检查代替。具体规范按需读取所选 `layered-project-explainer`。

需要灵感才读 [作品与工程工具索引](references/resources.md)；需要扩充集合才读 [目录字段约定](references/catalog-contract.md)。新源必须加入固定版本的 catalog，不能因为网页推荐或模糊关键词就执行任意安装命令。
