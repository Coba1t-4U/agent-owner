# 新型配电系统恢复智能体（DSH 底座）

以《电力现货市场力监测与风险防控智能体平台》分享包里的 **DeepSeek Harness 源码**（0.2.0-rc.2）
为底座，剥离原市场力业务后重搭的独立工程。

## 一、与原平台的关系

- 保留：DSH 框架（Agent Loop / 会话 / 工具 / 客户端 / 构建脚本）、Electron 与便携打包脚本。
- 删除：`integrations/market-power`（案件、市场力指标、出清服务、监管面板整套）。
- 替换：品牌、界面文案、欢迎页图形、命令列表、设置页说明。

## 二、改了什么

| 位置 | 改动 |
|---|---|
| `packages/client/ui-brand-official/src/client/Brand.tsx` | 绿底白闪电图标 + 「新型配电系统恢复智能体」 |
| `packages/client/ui-brand-official/src/client/index.ts` | 只注册侧栏品牌槽与首页品牌槽；删除案件导入弹窗、监管结果/文件侧栏、命令注册 |
| `packages/client/ui-brand-official/src/client/MarketPanels.tsx` | 已删除 |
| `packages/client/ui-conversation/src/client/locales.ts` | `hero.headline` → 开始一次配电系统恢复分析；`hero.preview` → 预览版 |
| `apps/desktop/src/locale.ts`、`lib/*.cjs`、`scripts/electron-builder-config.mjs` | 产品名与菜单文案换成新型配电系统恢复智能体 |
| `apps/desktop/renderer/assets/` | `market-brand.svg` → `restore-brand.svg`（自绘） |
| `packages/client/ui-settings-models/src/client/locales.ts` | 设置页欢迎说明改成恢复分析 |
| `packages/client/ui-commands/src/client/presentation.ts` | 移除 `import-market-case` 命令 |

## 三、怎么跑

打开桌面快捷方式「新型配电系统恢复智能体」。项目目录里的 `启动源码版.bat` 和 `启动离线版.bat` 都进入同一应用，使用 `var/dsh-home` 的会话和配置。

在对话输入框左下角点击当前大模型，再点「模型」。DeepSeek-V41-Flash 和 DeepSeek-V4-Pro 使用联网推理，Qwen2.5-3B（离线）使用本机推理。需要本地模型独立安装路径时，将 `engine` 和 `model` 两个目录放入 `var/restoration-llm`，或使用环境变量 `RESTORE_LOCAL_LLM_ROOT` 指向该目录。默认启动器也可发现现有离线运行时。

输入框右下角的「选择网络模型」用于选择电网算例。算例预检、HiGHS 候选排序和 OpenDSS 三相校核均在本机执行。

## 四、构建注意

1. **完整 `pnpm build` 会失败**：`packages/experimental/inspector` 的 `tsconfig.host.json`
   引用了若干未随包提供的 `src/worker/cdp/domains/runtime/*.ts`（分享包裁剪所致）。
2. `apps/web/dist` 是从发行包 `harness-runtime.tar.gz` 中解出的现成前端产物（196 个文件）。
3. 只改客户端插件时，按包单独重建即可，不必跑全量构建：

```powershell
cd packages\client\ui-brand-official
node ..\..\..\node_modules\typescript\bin\tsc -b tsconfig.json --force
node ..\..\..\node_modules\tsdown\dist\run.mjs
```

4. `tsdown` 必须在该包目录内执行，否则入口解析不到。

## 五、恢复业务入口

- 在「任务与结果」进入「恢复业务流程与预检」，选定网络后点击「编辑恢复任务」。保存的运行结果附候选校核证据和馈线状态回放。
- 在「库」的「数据库」打开「OpenDSS 模型」，导入本次计算所需的入口脚本和依赖文件。IEEE 13 与 IEEE 123 可复算原生基准潮流。符合转换条件的模型可在逐相核对通过后生成恢复任务模板。

## 六、来源与许可

底座为 DeepSeek Harness 开源工程（MIT），来源与许可文件保留在仓库根目录。
