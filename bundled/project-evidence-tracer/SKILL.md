---
name: project-evidence-tracer
description: Trace a software feature or BI visual to actual components, APIs, measures, queries, transformations, and source fields before explaining a project. Use when provenance or implementation evidence is needed; not for designing visuals or executing speculative SQL.
---

# Project Evidence Tracer

从一个真实页面对象、业务结果或用户操作建立可核查的路径。先使用已有代码、配置、模型、schema、查询和业务定义，再解释它们；截图只能证明布局和标签。

## 追溯路径

- 自建软件：页面对象 → 组件/状态 → 数据绑定 → API/查询 → 服务/模型 → 存储与字段。
- BI：报告/页面/visual → 数据集或语义模型 → 度量及关系 → DAX、Power Query、SQL 等转换 → 来源。
- 纯软件：用户操作 → 状态变化 → 关键调用/事件 → 返回结果；不把目录结构直接当作运行过程。

明确区分静态依赖、运行时调用与数据血缘。没有运行证据就标注为静态分析；无法确认的连接标为推断或未知。

## 每个关键对象的记录

保存稳定 ID、业务名与技术名、输入输出、关系类型、转换规则、证据文件与位置、版本和核验状态。实际项目需要时补充负责人、刷新、缓存和权限条件。

数据路径同时记录值来源和行选择依赖：字段、粒度、JOIN 键与基数、筛选、聚合、分组、去重、空值、单位、时间范围与时区。某字段即使未显示在输出中，也可能通过 WHERE 或 JOIN 改变结果。

模板 SQL 需要时先使用项目已有工具编译；动态 SQL、非 SQL 转换和外部系统未能解决的部分保留缺口。需要验证输出时，优先已有结果与测试；实际查询必须处于用户授权范围。

## 交付给讲解技能

交付简洁的对象清单、关系、业务定义、证据位置和未解决事项。让业务层、机制层与证据层共用这些稳定对象。事实数据与解释文字分开维护；示例表、示例 SQL 和假设数字均标注为演示。

完整三层呈现由 `layered-project-explainer` 等讲解技能负责；不要为了画面完整而编造来源或算法。
