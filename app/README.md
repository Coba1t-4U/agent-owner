# 以 DSH 为底座的品牌化界面

本目录把 DSH 的 Web 界面换成本项目的品牌，形态对齐「配电网供电可靠性智能体」：
同一个 DSH 外壳（左栏 新会话 / 插件 / 自动化任务 / 工作区），只替换品牌标识。

## 一、机制（从对方的安装目录反推，已核对）

~~~
F:\BaiduNetdiskDownload\DistributionReliabilityAgentTrial\
  package.json              dsh.bundle.patch -> ./config/cordis.patch.yml
  config/cordis.patch.yml   组合 DSH 插件栈（llm/session/tools/skills + 领域插件）
  config/ui.patch.yml       locale、preset、禁用默认工具、插入品牌插件
  desktop/harness-plugin/   浏览器端插件：client.tsx 注册 sidebar.brand.mark / name
~~~

对方品牌插件的关键三行（原样摘自 client.tsx）：

~~~tsx
ctx.slots.inject('sidebar.brand.mark', () => ctx.slots.register({name:'sidebar.brand.mark'}, () => <img src={APP_ICON} .../>));
ctx.slots.inject('sidebar.brand.name', () => ctx.slots.register({name:'sidebar.brand.name'}, () => <span>{APP_NAME}</span>));
ctx.slots.inject('conversation.hero.brand.mark', ...)
~~~

## 二、本项目的实现

`client-plugin/` 是一个 DSH 浏览器端插件（`dsh.client.inject: [ui-renderer, ui-sidebar]`），
只做两件事：侧栏图标、侧栏名称。不引入 React JSX，用 `createElement`，构建走仓库自带的 tsdown。

构建（在 DSH 源码树里）：

~~~powershell
cd <dsh>
node node_modules\typescript\bin\tsc -b packages\client\ui-restore-brand\tsconfig.json
cd packages\client\ui-restore-brand
node ..\..\..\node_modules\tsdown\dist\run.mjs
~~~

产物：`lib/index.js`（宿主空壳）+ `lib/client.js`（浏览器端，2.6 KB）。

## 三、启动

~~~powershell
cd <dsh>
node apps\cli\lib\bin.js --profile web --patch .\restore-ui.patch.yml --no-open --port 8899
~~~

打开输出的带 token 链接即可。`restore-ui.patch.yml` 做三件事：
禁用官方品牌插件、`locale.preference=zh`、插入本项目品牌插件与 `tool-restore-agent`。

## 四、已对齐 / 未对齐

| 项目 | 状态 |
|---|---|
| DSH 外壳（侧栏、会话、工作区） | 一致 |
| 侧栏品牌图标 + 名称 | 已换成本项目 |
| 配色/暗色主题 | 一致（DSH 默认） |
| 欢迎页大标题 | **未改**，仍是 DSH 的「探索未至之境」（`hero.headline` 在 ui-conversation 的 locale 里，插件层改不动） |
| 首页品牌大图标 | **未生效**：`conversation.hero.brand.mark` 在当前组合里未声明该槽，注册被 try/catch 跳过 |
| 库 / 任务与结果 / 技能 / 设置 等入口 | **未做**：对方是自研 client 插件注册 `main`、`settings.section` 等槽，属于业务面板，不是换肤 |
| 输入框里的「知识库 / 内置示例」下拉 | **未做**，同上 |

要做成完全一样的，需要写对方那种规模的浏览器端插件（他们 `lib/client.js` 317 KB，20+ 个面板）。
