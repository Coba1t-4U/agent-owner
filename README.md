# 新型配电系统恢复智能体

当前恢复引擎版本为 **1.3.0**。

面向配电网故障隔离后的离线转供推演。使用 HiGHS 对候选方案排序，由本机 OpenDSS 逐状态计算三相潮流。恢复任务表单、候选自动补选、馈线回放和证据查询共用同一套计算服务。

## Windows 启动

准备仓库 `package.json` 所列版本的 Node.js 与 pnpm，以及 Python 3.12。在仓库根目录执行以下命令。

```powershell
pnpm install --frozen-lockfile
py -3.12 -m venv var/restoration-engine
.\var\restoration-engine\Scripts\python.exe -m pip install -r integrations/restore-agent/requirements.lock.txt
powershell -NoProfile -ExecutionPolicy Bypass -File .\启动源码版.ps1
```

启动器会初始化项目专用的会话与配置目录，并索引随仓库发布的公开导读。系统使用浏览器显示界面，也可通过本地 Electron 运行时打开桌面窗口。

在对话输入框左下角点击当前模型，再点「模型」，可切换联网 DeepSeek Flash、DeepSeek Pro 或本地 Qwen2.5-3B。联网推理按账户或 API 配置连接 DeepSeek。本地推理需要按下列结构准备 llama.cpp 与模型文件。

```text
var/restoration-llm/
  engine/llama-server.exe
  model/Qwen2.5-3B-Instruct-q4_k_m.gguf
```

也可设置 `RESTORE_LOCAL_LLM_ROOT` 指向相同结构的既有运行环境。模型权重及机器专用运行数据单独安装。

## 恢复分析

- 右下角「选择网络模型」提供 21 个内置恢复算例。
- 从「任务与结果」进入「恢复业务流程与预检」，选定网络并编辑恢复任务。归档结果附逐状态、分相电气证据及馈线回放。
- 「库 → 数据库 → OpenDSS 模型」支持导入原生 DSS 入口及同目录依赖，并复算 IEEE 13 和 IEEE 123 基准潮流。
- 「内置21 千节点馈线恢复」包含 1,201 个模型母线，验收的转供断面包含 1,200 个带电母线与 3,600 个相节点。

领域代码、内置模型和配置位于 `integrations/restore-agent`。恢复计算使用本机引擎，输出供研究推演和专业复核。

## 许可

DeepSeek Harness 底座沿用仓库的 MIT 许可。OpenDSS 公共样例包含各自的来源和许可文件。
