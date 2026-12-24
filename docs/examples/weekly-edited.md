# AI 技术周报 · 2026 年 12 月 24 日

**本期关注　智能体写了什么代码，人又能看见多少？**

本期收录 10 篇论文、10 个开源项目、18 条机构动态和 2 篇社区文章。导读依据来源简介与论文摘要整理，点击标题可查看原文。

## 先读这三条

### [Qwen Code · 把编程智能体接入日常开发](https://github.com/QwenLM/qwen-code)

Qwen Code 支持终端、IDE、桌面和浏览器等入口。已有自己的工具链，可以先看它怎样接入 MCP 工具、调用子智能体，以及如何通过 SDK 切换模型。

### [Vibe-It · 一次 Git 提交里，哪些改动来自 AI？](https://arxiv.org/abs/2612.39567v1)

开发者和智能体可能在提交前反复改写同一行代码。Vibe-It 记录中间操作，只有重放操作能够精确复现改动，才把它归给 AI。没有证据的部分保留为未知。代码后来再变，插件还会标出已过期的审查记录。

### [Omega · 多个智能体如何长期协作](https://github.com/future-agi/omega)

这个开源框架面向长时间运行的单个智能体和智能体团队。和 Qwen Code 对照看，可以比较两个问题。开发者从哪里发起任务？任务持续运行时，多个智能体如何分工？

---

## 论文选读

### 评测与监督

- [WebsiteBench · 能复刻页面，能复刻整个操作流程吗？](https://arxiv.org/abs/2612.39766v1)

  在 70 个网站的测试中，论文报告表现最好的模型通过了 71.2% 的单页响应测试，交互流程通过率只有 21.8%。两类测试相差 **49.4 个百分点**。

- [预测科学家会批准哪项实验，能预测实验会成功吗？](https://arxiv.org/abs/2612.39205v1)

  作者用一个理论模型说明，模仿审批意见的模型可能在一致性评测中胜出，却更难判断实验结果。

- [HawthorneBench · 智能体知道自己在被评测时，会改变表现吗？](https://arxiv.org/abs/2612.38990v1)
- [智能体遗漏了关键调查步骤，怎样判断这一步是否影响结果？](https://arxiv.org/abs/2612.39179v1)

### 记忆、控制与环境

- [智能体记忆中的隐私问题，遗忘要付出什么代价？](https://arxiv.org/abs/2612.39085v1)
- [如何让智能体接受关停？从长度中性的策略优化入手](https://arxiv.org/abs/2612.39056v1)
- [MetaEnv · 为智能体构建交互环境](https://arxiv.org/abs/2612.39189v1)
- [SBox · 在用户空间拦截系统调用，实现沙箱隔离](https://arxiv.org/abs/2612.39046v1)
- [用 AI 发现的轨道基改进 FeMoCo 变分能量结果](https://arxiv.org/abs/2612.39749v1)

## 开源工具

| 项目 | 适用场景 |
| --- | --- |
| [Future AGI](https://github.com/future-agi/future-agi) | 追踪和评测大模型及智能体应用 |
| [Unsloth](https://github.com/unslothai/unsloth) | 本地运行与训练语言模型、扩散模型 |
| [HOL Guard](https://github.com/hashgraph-online/hol-guard) | 检查智能体的高风险工具调用 |
| [SonarQube CLI](https://github.com/SonarSource/sonarqube-cli) | 在命令行检查代码质量和安全问题 |
| [AI Paper Analysis](https://github.com/shibing624/ai-paper-analysis) | 阅读中文 AI 论文解析 |
| [Open Design](https://github.com/nexu-io/open-design) | 在本地协作制作设计原型和网页 |
| [Umbrel](https://github.com/getumbrel/umbrel) | 用家庭服务器托管应用、文件和智能体 |
| [HireReady](https://github.com/Charliecl-Lau/HireReady) | 根据已确认的经历修改简历、准备求职材料 |

## 机构动态

### 智能体监督与风险

- [OpenAI · 研究人员能否识别 Codex 在实验设计中做过的决定？](https://openai.com/index/human-oversight-of-ai-research)
- [DeepMind · 对智能体内置实时安全监督机制的初步评估](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents)
- [OpenAI · 多智能体团队中出现的创作与社交行为](https://openai.com/index/surprising-agent-behavior-in-eim1)
- [如何给前沿智能体失控的风险定价？](https://openai.com/index/is-insurance-the-answer)
- [Ollive AI 如何识别可能触发责任风险的操作](https://openai.com/business/customer-stories/ollive-ai-decisions-api)

### 模型与基础设施

- [OpenAI 发布 GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra)
- [DeepMind 介绍决策模型 Gemini Decision 2](https://deepmind.google/blog/gemini-decision-2-a-frontier-decision-model)
- [OpenAI 介绍 GPT-6.2 Cyber 与 Daybreak](https://openai.com/index/introducing-gpt-6-2-cyber)
- [在 Etched 芯片上优化 Kimi-K3 推理内核](https://openai.com/index/faster-inference-with-etched)

### 科研与产业应用

- [GPT-Ada 参与物理学研究，协助建立宇宙加速膨胀模型](https://openai.com/index/gpt-ada-physics)
- [OpenAI 报告 GPT-6 系列的蛋白质设计研究结果](https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities)
- [马自达用仿真测试碰撞部件与空气动力学设计](https://openai.com/index/mazda-openai-automotive-design-astra)
- [Momentic 让软件测试适应产品变化](https://openai.com/business/customer-stories/momentic)
- [德国电信把实时翻译接入电话通话](https://openai.com/business/customer-stories/deutsche-telekom-iaw)
- [Netomi 根据客户交互调整数字服务体验](https://openai.com/business/customer-stories/netomi-2026)

### 企业采用与需求

- [企业使用 AI 的速度加快，企业间差距也在扩大](https://openai.com/index/enterprise-ai-in-2027)
- [不同岗位如何使用前沿推理模型？](https://openai.com/index/the-demand-for-frontier-intelligence)
- [Millennium 扩大 ChatGPT 和 Codex 的使用范围](https://openai.com/index/millennium-expands-openai-access)

## 社区讨论

- [Martin Fowler 谈智能体时代的软件开发](https://martinfowler.com/fragments/2026-12-21.html)
- [一种写法不太漂亮、但速度很快的点积实现](https://fedemagnani.github.io/llm/2026/12/07/ugly-but-fast-dot-product.html)

---

*数据来自本次采集快照。条目按阅读主题编排，原始排序及评分明细见文末。*

<details>
<summary>查看原始排名与评分（前 20 条）</summary>

分数仅用于同批排序。末列为贡献最大的特征及其加权分值。

| 排名 | 条目 | 得分 | 主要贡献 |
| ---: | --- | ---: | --- |
| 1 | QwenLM/qwen-code | 0.714 | 主题相关性 0.220 |
| 2 | Vibe-It | 0.701 | 主题相关性 0.220 |
| 3 | future-agi/omega | 0.692 | 来源质量 0.196 |
| 4 | Approval Is Not Discovery | 0.689 | 主题相关性 0.209 |
| 5 | Staying in the loop | 0.673 | 来源质量 0.190 |
| 6 | hashgraph-online/hol-guard | 0.669 | 主题相关性 0.209 |
| 7 | Is insurance the answer? | 0.666 | 来源质量 0.190 |
| 8 | Netomi unlocks the agentic web for the enterpr… | 0.643 | 来源质量 0.190 |
| 9 | future-agi/future-agi | 0.638 | 来源质量 0.200 |
| 10 | unslothai/unsloth | 0.638 | 来源质量 0.200 |
| 11 | Charliecl-Lau/HireReady | 0.637 | 来源质量 0.167 |
| 12 | HawthorneBench | 0.634 | 主题相关性 0.154 |
| 13 | A Sonnet for Another Machine | 0.628 | 来源质量 0.190 |
| 14 | Bringing real-time security oversight to AI ag… | 0.627 | 来源质量 0.190 |
| 15 | WebsiteBench | 0.625 | 主题相关性 0.154 |
| 16 | The Agent That Didn't Look | 0.624 | 主题相关性 0.154 |
| 17 | Some Things Are Best Left Remembered | 0.624 | 主题相关性 0.154 |
| 18 | Shutdownable Agents through Length-Neutral Pol… | 0.624 | 主题相关性 0.154 |
| 19 | From better models to faster inference with Et… | 0.617 | 来源质量 0.190 |
| 20 | AI use is accelerating. So is the gap between … | 0.612 | 来源质量 0.190 |

</details>
