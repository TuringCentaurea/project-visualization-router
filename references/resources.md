# 仅供参考的作品、视频与工程工具

本文件用于选型与灵感，不属于自动安装目录。可安装 skill 的唯一数据源是根目录 catalog.json。以下研究记录截至 2026-12-05；stars 只作日期快照。

# 社区作品与 skills 选型参考

核查日期：2026-12-05。Stars 是当天 GitHub API 读数，仅表示关注度。以下区分可直接采用的 skill、特定主题的成品案例，以及视频参考；不把它们当成同一种工具。没有安装或执行以下第三方 skills。

## 优先体验的成品

| 作品 | 为什么值得看 | 应迁移到项目交接的能力 | 使用边界 |
|---|---|---|---|
| [Internal Combustion Engine — Bartosz Ciechanowski](https://ciechanow.ski/internal-combustion-engine/) | 与发动机拆解的需求直接对应；实测可拖动旋转运行中的结构，文章逐段讲解零件机制 | 从完整对象到局部机制；颜色与部件一致；动作和解释相互支持 | 个人交互作品，不是 AI skill；这里只作设计参考，不假设素材可随意复用 |
| [LLM Visualization](https://bbycroft.net/llm) · [GitHub：bbycroft/llm-viz](https://github.com/bbycroft/llm-viz) · 5,609 ★ | 已打开实际页面；抽象模型被展开成三维层次，章节与讲解按钮引导阅读 | 同一结构上的全局定位、逐步聚焦与不同解释密度 | 特定模型的讲解产品，不会自动读取任意仓库；MIT 有仓库说明的排除范围 |
| [Transformer Explainer](https://poloclub.github.io/transformer-explainer/) · [GitHub](https://github.com/poloclub/transformer-explainer) · 9,263 ★ | 仓库与演示展示浏览器内输入、生成参数和内部计算过程 | 让输入、机制和输出同步，读者操作后看到计算变化 | 研究团队的特定主题产品，不是通用项目导入器；MIT |

## 推荐的 skill 组合

| 项目 | Stars / 许可 | 对本需求的作用 | 边界 |
|---|---|---|---|
| [nicobailon/visual-explainer](https://github.com/nicobailon/visual-explainer) | 11,500 / MIT | 交互解释的优先基础：HTML 讲解、机制图、逐步回放、项目回顾和代码证据核查；当前入口强调图形与机制，Mermaid 为按需选项 | 需要提供可靠项目资料；产物仍要逐个检查，不能保证自动理解完整业务 |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 122,210 / Apache-2.0 | 产品体验与视觉打磨：布局、文字、层级、引导、动效、适配、审视与修正 | 不负责推导 SQL 血缘；设计质量仍取决于上下文和实际迭代 |
| [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) | 4,844 / MIT | 确实需要三维时补充场景、模型、动画、射线选择与相机控制等实现能力 | 工程能力集合，不会自动提供好的讲解故事；三维不是默认要求 |
| [intincrab/blueprint](https://github.com/intincrab/blueprint) · [可操作示例](https://blueprint.intincrab.com/) | 95 / MIT | 小而贴切：用抽屉等具体形象讲缓存，通过逐步出现的部件解释机制；支持大系统链接到子场景 | 低星、小众项目；审美偏蓝图/专利纸。网站是 21 个预制案例的播放器，不是在线任意问题生成器 |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 158,934 / MIT | 可作为另一条 UI 设计方向的候选，与 Impeccable 比较实际页面效果 | 高关注不等于适合机制解释；不据此宣称它能自动完成项目理解或数据血缘 |

已查阅的实际入口：[Visual Explainer SKILL.md](https://github.com/nicobailon/visual-explainer/blob/main/plugins/visual-explainer/SKILL.md)、[Impeccable SKILL.md](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/SKILL.md)、[Three.js Interaction SKILL.md](https://github.com/CloudAI-X/threejs-skills/blob/main/skills/threejs-interaction/SKILL.md)、[Blueprint SKILL.md](https://github.com/intincrab/blueprint/blob/main/SKILL.md)。

建议先用本地 `layered-project-explainer` 确定受众、事实、层次与验收，再按现有环境选用 Visual Explainer 生成机制讲解，借鉴或使用 Impeccable 做视觉迭代；需要空间表达时才增加 Three.js 能力。Blueprint 适合独立的短机制说明。无需同时安装全部候选，安装方式与兼容性应在真正采用时按当前仓库核实。

## 视频：带着不同的问题观看

1. [AI Coding Daily：NEW Visual Explainer Skill: HTML Plans/Summaries](https://www.youtube.com/watch?v=tdKDHLgQCgY)，2026-02-28。第三方演示；关注终端/文本如何变成可阅读页面。视频早于当前 skill 版本，旧命令与默认风格可能已变化。
2. [Github Awesome：Visual Explainer](https://www.youtube.com/watch?v=BcRjmNezsjQ)，2026-02-23。第三方快速介绍，适合先判断产物方向是否合适。
3. [B站：UI UX Pro Max Skill 的 Codex 安装实测](https://www.bilibili.com/video/BV1vj6gB9Eqy/)，作者蠢杠杠。链接与标题经[中文资源索引](https://www.skill-cn.com/practice/252)核对；本次未在 B 站逐段播放。关注页面成品，不把安装演示视为血缘功能证明。
4. [3Blue1Brown：But what is a Fourier series? From heat flow to drawing with circles](https://www.youtube.com/watch?v=r6sGWTCMz2k)，2019-06-30。与“圆的叠加最终画出图像”的例子直接相关；用于学习抽象关系如何变成可见动作。视频叙事与可自由操作的网页是不同交付形式。

视频标题、链接与可获得的介绍已核对，不代表本次完整观看或实测其中每个步骤。与具体仓库能力有关的判断优先依据当前源码入口和演示，而不是视频宣传。

## 选择时只保留三项决策

- **解释是否成立：** 操作是否改变了有意义的输入、状态或结果，能否追到真实来源。
- **产品是否易读：** 非技术读者是否知道从哪里开始，深入后是否保持上下文，视觉是否帮助理解。
- **能否维护：** 事实模型与画面能否同步更新，证据是否可追溯，采用的开源许可和技术栈是否适用。

一个项目的高 star、精致截图或三维效果，都不能替代这些检查。


## 按需使用的工程基础

- [FlowScope](https://github.com/pondpilot/flowscope)：SQL 字段追踪与局部聚焦。
- [React Flow](https://github.com/xyflow/xyflow)：定制图形交互组件，不自动提取业务事实。
- [DataHub](https://github.com/datahub-project/datahub) 与 [OpenMetadata](https://github.com/open-metadata/OpenMetadata)：跨系统数据目录与血缘。
- [dbt exposures](https://docs.getdbt.com/docs/build/exposures)：下游资产与模型依赖。
- [LikeC4](https://github.com/likec4/likec4)：软件架构建模参考。

这些工具按项目需要评估，不通过本路由器安装，也不代表最终运营界面的视觉标准。
