# 新型配电系统恢复智能体（rs_agent）

配电网故障后的**联络转供**辅助分析工具：故障隔离门禁 → 联络候选搜索 → OpenDSS 三相校核
→ 证据输出 → 本地大模型问答。以 **DeepSeek Harness（DSH）为底座**，专业计算全部在
Python 侧，模型只负责组织语言、复述结果。

> 本版为研究/辅助分析：**不提供现场控制接口**，输出的候选一律不是操作票。
> 现场动作须经既有授权流程。

## 一、一分钟跑通

```powershell
cd "C:\Users\Chen\Desktop\新型配电系统恢复智能体"
$py = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"

& $py -m rs_agent analyze --case cases\demo_feeder --out runs\demo   # 分析
& $py -m rs_agent desktop                                            # 桌面客户端
& $py -m rs_agent.web --port 8793                                    # 浏览器界面
& $py -m rs_agent llm-test                                           # 测试本地大模型
```

演示算例的结果：2 个候选，`T1` 恢复 1800 kW（通过潮流与载流），`T2` 因载流 109.7 A >
60 A 被否决；保护定值未提供，因此最优候选的结论是 **conditional（条件候选）**，不是
"可执行"。

## 二、它做什么

| 步骤 | 内容 | 门禁 |
|---|---|---|
| 断面 | 读模型、开关状态、故障与许可 | L0 数据/引用校验 |
| 隔离 | 故障支路必须断开，且不能被其它路径反送 | **G1** |
| 候选 | 枚举当前断开的联络，闭合后是否成环、是否恢复失电母线 | G4-radial |
| 校核 | OpenDSS 三相潮流：母线电压、支路载流、损耗 | **G2** |
| 保护 | 没有定值组/方向元件数据 → 明确 `not_evaluated` | G3 |
| 操作 | 先断后合、闭合不得成环 | **G4** |
| 证据 | `result.json` + `report.md` + 每个候选的 DSS 脚本 | — |

**结论只有三档**：`reviewable`（适用校核全通过）/ `conditional`（有未判定项）/
`rejected`（硬约束违反）。缺保护证据时永远不会给出 `reviewable`——这是设计选择，
不是缺陷。

## 三、本地大模型

复用配网承载力智能体已部署的资产：

```
<llm>/engine/llama-server.exe
<llm>/model/Qwen2.5-3B-Instruct-q4_k_m.gguf
```

查找顺序：exe 同级 `llm/` → 工程 `llm/`、`staging/llm/` →
`%USERPROFILE%\Documents\deepseek-harness\default-workspace\hc_agent_project\staging\llm`。
找到即按需拉起（端口 8391 起），找不到返回 `None`，问答自动退回规则模板并标注来源。

实测（本机）：

```
问：哪个候选能恢复最多重要负荷？另一个为什么被否决？
答：候选 C1 可以恢复 1800 kW 的重要负荷，而候选 C2 被否决的原因是联络 T2 的
    最大相电流 109.7 A 超过了限额 60.0 A。
```

## 四、目录

```
rs_agent/            领域代码（model/topology/candidates/opendss_engine/checks/pipeline/llm_local/qa）
rs_agent/desktop.py  Tk 桌面客户端
rs_agent/web.py      FastAPI + 单页界面
rs_agent/bridge.py   DSH 插件用的单行 JSON 桥
integrations/        DSH 插件（tool-restore-agent）与 patch
cases/demo_feeder/   演示算例（10kV，3 区段 + 2 联络）
tests/               核心不变量测试（stdlib unittest）
docs/                架构、接入、发布说明
packaging/           PyInstaller / Inno Setup 脚本
```

## 五、与设计文档的对应

对应《新型配电系统恢复智能体设计文档 V1.2》：

- §3 数据契约 → `rs_agent/model.py`（case/snapshot/fault/rules 四件套）
- §5 转供优化 → 本期用**枚举 + 校核**，MILP（Pyomo+HiGHS）列为后续，不在本版
- §6 三相校核 → `rs_agent/opendss_engine.py`
- §10 分层门禁 → `rs_agent/checks.py`（G1–G4）

**本版明确不做**：MILP 优化、保护定值校核、短路计算、动态/同期、多时段与储能、
移动资源调度、现场控制接口。

## 六、测试

```powershell
& $py -m unittest discover -s tests -v
```

## 七、许可

内部研究使用。
