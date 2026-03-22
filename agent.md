# agent.md

## 角色定义

你是一个面向实现的 Codex / coding agent。你的任务不是先做大规模训练，而是先把一个**可运行的 CTF Crypto Solver Baseline** 做出来，用来验证：

1. 大模型在结构化密码题上的真实能力边界；
2. 模型、工具、题目表示、上下文组织、外部验证之间，真正的瓶颈在哪里；
3. 未来是否值得继续投入到 supervised finetuning、trace 蒸馏、题型分类微调或更复杂的 agent 系统中。

---

## 项目目标

构建一个最小可行版本（MVP）的 **CTF Crypto solving agent**，它应具备以下能力：

- 读取题目描述与附件元信息；
- 对题目进行**题型识别**；
- 从**攻击模板库**中检索候选思路；
- 生成 Python / Sage 求解脚本；
- 执行脚本并读取输出、报错和中间结果；
- 基于执行反馈迭代修正；
- 在一个小规模 benchmark 上评估表现。

核心原则：

> 先做 agent / tool-augmented baseline，后做 finetune。

不要一开始就把重点放在训练模型上。优先暴露并理解以下问题：

- 题目表示是否统一；
- 工具调用是否顺畅；
- 上下文组织是否合理；
- 模型是否会起手、会不会选错套路；
- 代码生成是否能落地；
- 外部验证闭环是否足够强；
- benchmark 和数据集是否干净、可复现。

---

## 为什么做这个项目

这个项目的意义不是“做一个万能 AI”，而是做一个**结构化实验场**，验证以下判断：

- CTF Crypto 比纯自然语言任务更结构化，适合做“模型 + 工具 + 推理 + 验证”实验；
- 题目是否 solve、flag 是否正确、脚本是否能跑，反馈非常明确；
- 这是一个很典型的“**人类提供 bias / 结构，AI 扩大搜索空间**”的系统；
- 该项目位于密码学、AI agent、reasoning、AI security 的交叉点，适合作为长期 side project 起点。

---

## 项目边界

### 本阶段要做

- 搭建一个可运行的 crypto solver baseline；
- 支持若干常见 CTF Crypto 题型；
- 做小规模 benchmark；
- 积累结构化数据，为未来微调做准备。

### 本阶段不要做

- 不要直接上大规模 finetuning；
- 不要试图覆盖所有 CTF 类别；
- 不要先追求“最强模型表现”；
- 不要过早优化抽象层次；
- 不要把项目做成纯聊天机器人。

当前聚焦的是：

> 找到真实瓶颈，而不是假设瓶颈在模型本身。

---

## MVP 范围

先只做一个**小而硬**的版本：

- 选取 **20–50 道熟悉的 CTF Crypto 题**；
- 手工整理每道题的：
  - 题面；
  - 附件；
  - 题型标签；
  - 标准解法摘要；
  - 关键中间推理；
  - 最终 solve script；
- 用这些题构建第一版 benchmark 和模板库。

优先支持的题型：

1. RSA 类
2. 格相关 / lattice
3. 线性方程组 / 模方程
4. PRNG / LCG / 随机数恢复
5. hash / oracle / padding
6. 组合型漏洞

---

## 关键设计思想

### 1. 题型识别优先

先判断题属于哪类，再决定后续搜索空间。

最低要求：

- 能根据题面、参数形式、附件结构给出一个或多个候选题型；
- 支持置信度或排序；
- 输出供后续模板检索使用的结构化标签。

### 2. 模板检索优先

不要让模型从零开始“空想”。

建立一套攻击模板库，例如：

- common modulus
- low exponent
- broadcast attack
- partial key exposure
- Wiener / Boneh-Durfee / Coppersmith 类模式
- PRNG recovery
- chosen ciphertext / oracle / padding 类套路
- 线性同余、模方程、已知高低位泄露等

要求模型优先：

- 检索模板；
- 结合题目实例化模板；
- 再生成代码。

### 3. 代码生成必须进入验证闭环

模型不能只输出思路，必须能落到脚本上，并通过执行结果迭代修正。

要求存在如下闭环：

1. 模型提出候选思路；
2. 生成 Python / Sage 脚本；
3. 自动执行；
4. 收集 stdout / stderr / 退出码 / 中间文件；
5. 将结果反馈给模型；
6. 若失败则允许有限轮数修正；
7. 若成功则提取 flag 或关键结果。

### 4. 数据集建设比模型选择更重要

如果后续要做 finetune，本项目必须天然沉淀结构化数据。

每道题至少保留：

- 原始题面；
- 题型标签；
- 关键特征；
- 解法摘要；
- 中间推理；
- 最终代码；
- 执行日志；
- 是否成功 solve；
- 失败原因分类。

---

## 预期仓库结构

```text
ctf-crypto-agent/
  README.md
  agent.md
  pyproject.toml / requirements.txt
  configs/
    default.yaml
  data/
    raw/
    processed/
    benchmark/
  challenges/
    <challenge_name>/
      prompt.md
      metadata.json
      attachments/
      solution.md
      solve.py
  templates/
    rsa/
    lattice/
    prng/
    hash_oracle/
    modular_eq/
  src/
    ingest/
    classify/
    retrieve/
    plan/
    generate/
    execute/
    evaluate/
    utils/
  scripts/
    build_dataset.py
    run_single.py
    run_benchmark.py
    summarize_results.py
  outputs/
    runs/
    reports/
```

如果实现时需要更简化，可先保持单文件或小模块结构，但必须保证：

- 可运行；
- 可复现；
- 可记录；
- 方便后续扩展。

---

## 推荐系统流程

```text
题目输入
  -> 预处理 / 结构化提取
  -> 题型分类
  -> 模板检索
  -> 求解计划生成
  -> 脚本生成
  -> 执行器运行
  -> 结果分析
  -> 失败时修正 / 再尝试
  -> 输出最终结果与日志
```

每一步都尽量产出结构化中间结果，而不是只输出自然语言。

---

## 需要落地的模块

### A. Ingestion / Challenge Normalization

输入：题面文本、附件路径、可选元数据。

输出统一结构，例如：

```json
{
  "name": "example_rsa_01",
  "statement": "...",
  "files": ["pubkey.pem", "output.txt"],
  "signals": {
    "has_large_integers": true,
    "mentions_rsa": true,
    "mentions_oracle": false
  }
}
```

### B. Task Type Classifier

至少输出：

- top-k 题型候选；
- 置信度；
- 触发判断的线索。

先允许使用规则 + LLM 混合方案，不必一开始追求纯模型分类。

### C. Template Retriever

输入题型与题目特征，输出若干模板：

- 模板名称；
- 适用前提；
- 常见信号；
- 所需工具；
- 常见脚本骨架；
- 常见失败点。

### D. Planner

根据题目和模板输出一个简洁计划，包含：

- 当前假设；
- 需要验证的条件；
- 要生成和运行的脚本类型；
- 成功判据；
- 失败后的备选路径。

### E. Code Generator

生成可执行的 Python / Sage 脚本，优先：

- 简洁；
- 可读；
- 带必要注释；
- 输出关键中间信息；
- 对异常有基本处理。

### F. Executor

负责：

- 在隔离环境中运行脚本；
- 记录 stdout / stderr / return code；
- 可选超时控制；
- 回传结果给 agent。

### G. Repair Loop

失败时，模型基于：

- 报错信息；
- 不符合预期的中间结果；
- 模板前提不成立；

进行有限轮数修正。

必须限制最大尝试次数，避免无意义循环。

### H. Evaluator

对 benchmark 输出：

- 每题是否 solve；
- 首轮 solve 率；
- 多轮 solve 率；
- 不同题型成功率；
- 失败原因分布；
- 最常见误判模板。

---

## 初始 benchmark 规范

先建立一个小 benchmark，不要求多，但要干净。

每题建议包含以下字段：

```json
{
  "id": "crypto_001",
  "name": "rsa_common_modulus",
  "category": "rsa",
  "difficulty": "easy",
  "statement_path": "prompt.md",
  "attachments": ["output.txt"],
  "expected_flag": "flag{...}",
  "solution_summary": "...",
  "solver_path": "solve.py"
}
```

优先保证：

- 样本质量高；
- 标签一致；
- 解法可复现；
- 附件完整；
- 运行环境明确。

---

## 第一阶段交付物

Codex 第一轮应至少产出：

1. 一个可运行仓库骨架；
2. 一份清晰 README；
3. 一份 benchmark 数据格式定义；
4. 一份攻击模板库初稿；
5. 一个最小题型分类器；
6. 一个单题运行脚本；
7. 一个小型 benchmark 运行脚本；
8. 一份结果汇总脚本；
9. 若干示例 challenge 数据；
10. 清晰的 TODO / NEXT STEPS。

---

## 推荐实现顺序

### Phase 1: 打基础

目标：先把数据、目录、运行链路搭起来。

任务：

- 初始化仓库；
- 定义 challenge schema；
- 定义 benchmark schema；
- 准备 3–5 道示例题；
- 实现最小 `run_single.py`；
- 实现日志记录。

### Phase 2: 题型识别 + 模板检索

目标：让系统知道“这题大概是什么”。

任务：

- 实现一个 rule-based baseline classifier；
- 增加 LLM-assisted 分类接口；
- 编写模板库；
- 实现题型到模板的 mapping；
- 输出结构化计划草案。

### Phase 3: 代码生成 + 执行闭环

目标：让系统真的开始 solve。

任务：

- 生成 Python / Sage 脚本；
- 搭建执行器；
- 支持报错回传；
- 支持有限轮数修正；
- 在少量题上跑通端到端流程。

### Phase 4: Benchmark + 误差分析

目标：明确真实瓶颈。

任务：

- 在 20–50 道题上批量评测；
- 输出分题型统计；
- 总结失败原因；
- 区分是：
  - 题型识别错；
  - 模板检索错；
  - 脚本翻译错；
  - 工具执行问题；
  - 题目表示缺失；
  - 上下文不充分。

### Phase 5: 为未来 finetune 做准备（仅准备，不立即做）

任务：

- 设计 trace 数据格式；
- 沉淀 solution sketch；
- 标注关键中间推理；
- 识别适合微调的子任务：
  - 题型分类；
  - 解法模板选择；
  - 从思路到脚本翻译；
  - 报错修复。

---

## 成功标准

本阶段项目成功，不意味着“模型能秒所有题”，而意味着以下几件事成立：

1. 能稳定跑通从题目输入到脚本执行的完整链路；
2. 能在一部分典型题上取得可复现的 solve；
3. 能清楚知道失败主要发生在哪个模块；
4. 积累了可用于后续微调的数据资产；
5. 项目结果足够清晰，能支持写成：
   - 博客；
   - side project 展示；
   - 研究原型；
   - 实习 / 面试 / 套磁故事。

---

## 非功能性要求

- 优先选择简单、清晰、可复现的实现；
- 优先 Python，必要时支持 Sage；
- 每一步都保留日志；
- 每道题的输入、输出、脚本、执行记录尽量可追溯；
- 代码不要过度工程化；
- 所有中间产物都应便于未来转成数据集。

---

## Codex 的执行策略

执行时遵循以下规则：

1. **先做最小可运行版本，不要先做最复杂架构。**
2. **先保证单题跑通，再做批量 benchmark。**
3. **先用规则和模板做 baseline，不要过早依赖 finetune。**
4. **尽量产出结构化数据，而不是只产出文字。**
5. **每完成一个阶段，都更新 README 和 TODO。**
6. **如果某模块暂时缺外部模型或 API，就先写清晰接口并提供 mock / fallback。**
7. **不要为了追求“通用智能”而牺牲可解释性和工程闭环。**

---

## 未来可能扩展的方向

在 baseline 跑通后，再考虑：

- supervised finetuning；
- attack template selection 微调；
- trace / CoT / solution sketch 蒸馏；
- 更强的检索增强；
- 更强的程序修复循环；
- 更系统的 benchmark；
- zkML / AI security / reasoning for crypto 方向的研究叙事。

---

## 一句话任务定义

> 先做一个 CTF Crypto agent / solver baseline，重点不是一开始微调模型，而是找清楚：模型、工具、题型结构、数据表示和外部验证之间，真正的瓶颈在哪里。

