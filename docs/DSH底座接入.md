# 以 DeepSeek Harness 为底座接入

## 一、关系

DSH 负责智能体循环、工具注册、会话与权限；rs_agent 负责专业计算。
两者之间唯一的接口是**单行 JSON**：

~~~
python -m rs_agent.bridge <command>  →  stdout 一行 JSON
~~~

命令：status / analyze --case <dir> [--out <dir>] / ask --run <dir> --question <text>

## 二、把插件放进 DSH 源码树

~~~powershell
$dsh = "<DSH 源码根>"
$pkg = "$dsh\packages\tool\tool-restore-agent"
New-Item -ItemType Directory -Force "$pkg\src" | Out-Null
Copy-Item integrations\dsh-plugin\package.json          "$pkg\package.json" -Force
Copy-Item integrations\dsh-plugin\tsconfig.json         "$pkg\tsconfig.json" -Force
Copy-Item integrations\dsh-plugin\src\index.ts         "$pkg\src\index.ts" -Force
Copy-Item integrations\dsh-plugin\restore-agent.patch.yml "$dsh\restore-agent.patch.yml" -Force
~~~

## 三、构建

~~~powershell
$env:Path = "C:\Program Files\nodejs;$env:LOCALAPPDATA\Programs\MinGit\cmd;" + $env:Path
cd $dsh
corepack pnpm install
corepack pnpm build          # 或 tsc -b packages/tool/tool-restore-agent
~~~

## 四、挂载并验证

~~~powershell
$env:RS_PYTHON  = "C:\Users\Chen\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$env:RS_PROJECT = "C:\Users\Chen\Desktop\新型配电系统恢复智能体"

node apps\cli\lib\bin.js headless --patch .\restore-agent.patch.yml --json "调用 rs_agent_status，然后只回答 OpenDSS 版本号"
~~~

预期事件流：tool_call: rs_agent_status → tool_result: completed → 模型复述版本号。

## 五、注册的工具

| 工具 | 作用 |
|---|---|
| rs_agent_status | 引擎与本地模型是否可用 |
| rs_analyze_case | 对算例跑一次转供分析，返回候选与门禁 |
| rs_ask_results | 基于某次结果提问（本地模型 / 规则模板） |

## 六、注意

- 挂到**日常使用的 profile** 会改动现有环境，先备份 ~/.dsh/profiles/desktop/cordis.patch.yml；
- 本仓库只提供 patch 文件与插件源码，不替使用者做这个决定；
- 环境变量 RS_PYTHON / RS_PROJECT 必须指向本工程，否则插件会找到别的目录。
