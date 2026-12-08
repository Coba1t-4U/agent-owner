# 架构说明

## 一、分层

~~~
DSH（底座：智能体循环 / 工具注册 / 会话）
  └─ tool-restore-agent（TS 插件，Cordis）
       └─ spawn: python -m rs_agent.bridge <cmd>   ← 只走一行 JSON
            └─ rs_agent（Python 专业层）
                 ├─ model/topology/candidates   纯拓扑与枚举，无外部依赖
                 ├─ opendss_engine              OpenDSSDirect → 三相潮流
                 ├─ checks                       G1–G4 门禁
                 ├─ pipeline                     编排 + 证据落盘
                 └─ llm_local/qa                 llama.cpp + Qwen2.5-3B
~~~

**数字只从 Python 侧出去**：插件不做任何计算，DSH 只负责把工具结果组织进回答。

## 二、为什么引擎与智能体分开

| 理由 | 表现 |
|---|---|
| 可复算 | 每个候选生成独立 .dss，同一输入必然复现同一结果 |
| 可审计 | result.json 记录门禁、数值、单位、限值 |
| 可降级 | 模型不可用 → 规则模板；引擎不可用 → 明确 not_evaluated |
| 不越权 | 无控制接口，输出不是操作票 |

## 三、门禁设计

| 门禁 | 判据 | 失败后果 |
|---|---|---|
| G1 隔离 | 故障支路断开；无替代路径反送；must_open 保持断开 | 不进入候选搜索 |
| G2 潮流 | 带电母线 min/max 相电压在 [0.93, 1.07] pu | 候选 rejected |
| G2-amp | 支路最大相电流 ≤ 载流限额 × 系数 | 候选 rejected |
| G3 保护 | 无定值组数据 → not_evaluated | 候选最多 conditional |
| G4 操作 | 先断后合，闭合过程中不得成环 | 候选 rejected |
| G4-radial | 目标拓扑无环 | 断面直接否决 |

## 四、OpenDSS 适配的三个约定

1. **重建而非改状态**：每个候选重新生成完整算例，不用 Open/Close 命令，避免开关命令在不同版本上的行为差异。
2. **失电负荷置零**：只对带电母线建 Load，未恢复负荷单独统计，不进入潮流。
3. **单位口径**：电压 kV（相电压 = 线电压/√3），电流 A，损耗接口返回 W → 统一除以 1000 转 kW。

## 五、已知限制

- 单联络转供，不支持多联络组合重构；
- 无短路电流与保护定值 → G3 恒为 not_evaluated；
- 无动态/同期/储能时序；
- 候选排序是「重要负荷优先 + 总恢复量」，不是全局最优；
- 未实现 MILP（设计文档 §5.2 的 Pyomo+HiGHS 属后续阶段）。
