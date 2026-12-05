# Catalog 字段约定

`catalog.json` 是可安装技能的唯一目录。入口版本为 `schema_version: 1`；每个条目有固定含义，不把网页作品混进安装列表。

| 字段 | 类型 | 用途 |
|---|---|---|
| id | string | 稳定 ID，同时作为安装目录名；小写字母、数字、连字符 |
| description | string | 简短说明实际能力 |
| category | string | explain、trace、render、design 或 spatial |
| capabilities | string[] | 可供 `find --capability` 精确筛选的能力标签 |
| use_when / avoid_when | string[] | Agent 的适用与排除条件 |
| depends_on | string[] | 必须先安装的技能 ID；只声明真实依赖 |
| runtime | string[] | 使用时需要核对的环境；不自动安装 |
| required_files | string[] | 安装后应存在的文件，至少含 SKILL.md |
| source | object | bundled 或 github 来源 |
| license | string | 目录记录的许可名称；复用仍遵循源项目许可 |

本地 source：`{"type":"bundled","path":"bundled/skill-name"}`。

远程 source：`{"type":"github","repo":"owner/repo","ref":"完整的40位commit SHA","subdir":"path/to/skill"}`；根目录使用 `.`。

新增条目时核对真实 `SKILL.md`、相对资源、依赖、运行条件与许可。不要只凭仓库标题加入自动安装源。`python scripts/router.py find` 会检查基本目录约束；新增路由或依赖行为应增加相应测试。

多次 `--capability` 参数采用 AND 筛选；query 的空白分词采用候选文本匹配并排序，支持目录中出现的中文词，但没有语言模型语义检索。Agent 可先将自然语言任务转成能力标签，再做选择。

案例、视频和平台文档归入 `references/resources.md`，不得对这些链接运行 skill 安装。
