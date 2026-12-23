# SageOS 前端工程对照与接线总表（Screen-to-Code & Contract Matrix）

> **唯一导航手册与分工声明（ADR-0652 & v5 Final 咬合版）**：本表覆盖画布 **Layer 0–7 全量 148 张定稿 App 屏** 的真实源码落点、**Wave 0–4（`T-W0-01` ~ `T-W4-09`，共 27 张研发票据）**、**`A1–A16 / V1–V21` 验收编号** 与 **`evo-contracts.ts` 8 组共享 DTO** 接线契约；全局壳层、降噪工艺与核心工程索引见《Sage Desktop 2.7 · 前端工程对齐规范（Engineering Alignment Spec）》。两者数字口径 100% 一致（Layer 0–7 共 **148** 屏 + Layer 0 规范文档与原型 + Layer 8 网站端归档对照）。
>
> **真实目录约束（`apps/sage-shell/src/`）**：
> - 共享契约：`apps/sage-shell/src/domain/evo-contracts.ts`
> - 主进程：`apps/sage-shell/src/main/`
> - 桌面端渲染层（`apps/sage-shell/src/product/app/desktop/`）：仅存在 13 个真实子目录（`automation/`、`client/`、`composer/`、`experts/`、`extensions/`、`inbox/`、`knowledge/`、`market/`、`matter/`、`session/`、`settings/`、`ui/`、`workspace/`）及 5 个顶层文件（`desktop-home-content.tsx`、`desktop-sidebar-shell.tsx`、`login-page.tsx`、`first-run-frame.tsx`、`page.tsx`）。尚未建文件的页面已明确标注 **`[待新增]`**。

---

## 1. 全局壳层与路由变更清单（必先改 ADR 与门禁）

| 变更项 | 旧版仓库现状 | 2.7 定稿真源口径 | 必改门禁与影响范围 | 关联票据 / 验收 |
| --- | --- | --- | --- | --- |
| **① 侧栏「工作」分组** | 无独立顶置工作流入口或顺序混排 | 置顶新增 **工作流**，严格顺序：**工作流 → 进行中 → 收件 → 成果**；「工作流」不挂未读红点角标 | `desktop-sidebar-shell.tsx` 拓扑单测、`figma-surface-alignment` 路由契约、11 个一级列表页 Zone 0 状态舱 | `T-W0-01` · `A1 / V1` |
| **② 侧栏「资源」分组** | 入口分散或含历史智能体项 | 严格固定为 4 项：**专家 → 知识中心 → 扩展 → 自动化**；「工作区」首项固定为 **全部任务** | `desktop-sidebar-shell.tsx` 分组快照测试、`15b 全部任务列表` 高亮态校验 | `T-W0-01` · `A1 / V2` |
| **③ 扩展管理顶部收敛** | 顶部含「智能体」Tab 与旧分类 | 顶部统一收敛为 **市场 / 扩展包 / 连接器 / 技能**，彻底移除「智能体」（由「资源 › 专家」统一承接） | `extensions/` 与 `knowledge/monitor-and-search-pages.tsx` 路由守卫、Tab 枚举校验 | `T-W0-02` · `A2 / V3` |
| **④ A3 禁用词与工艺静态门禁** | 含 `MCP`/`Provider` 等工程词、`opacity-40` 与套娃边框 | 13 个卖家禁用词全仓主 UI 清零；`desktop-craft-addendum` 静态门禁（Zero Box-in-Box / Inverted-Border Ban / 实色禁用态 / `tabular-nums`） | CI Lint / Stylelint / Playwright 视觉回归门禁 | `T-W0-03` · `A3 / V4` |

---

## 2. `apps/sage-shell/src/domain/evo-contracts.ts` 8 组核心共享 DTO 与画板绑定关系

| 共享 DTO 名称 (`evo-contracts.ts`) | 绑定画板 Screen ID | 核心字段与契约硬约束 | 关联票据 / 验收 |
| --- | --- | --- | --- |
| **`ConnectorInstanceDTO`** | **A17 / A18 / A18b** | 6 大系统分类枚举、多店铺实例摘要（已验证账号/店铺）、权限档位（`readonly \| read_write_draft`）、四态真值与撤销影响面 | `T-W2-02` · `A9 / V10` |
| **`KnowledgeOwnershipScope` & `ExternalSourceRange`** | **39 / 39b / 42** | **六层归属**（`mine \| org \| domain \| scenario \| company \| sage_pack` 互斥单选，权限不向上冒）与 **外部范围**（`entire_connection \| selected_containers`）正交持久化；未知文档数一律输出 `"未知"`，绝不写 `0` | `T-W2-04` · `A11 / V12` |
| **`KnowledgeSelectionIntent`** | **03 / A04b / A07** | `default \| explicit_select \| explicit_none`；明确区分“已选择 ≠ 已加载”，严禁静默合并专家默认库或回退全工作区 | `T-W1-03` · `A6 / V6` |
| **`OperationStepReceipt`** | **A16b / A18 / 39** | 后台持久化操作收据：`partial_success`（单步重试）/ `timeout_unknown`（结果待核对，禁自动重发）/ `completed` | `T-W2-01` · `A8 / V9` |
| **`DiagnosticAction`** | **A08b** | 结构化输出契约与下游行动接缝（转成果 / 存自动化 / 派发专家 / 写回工作区） | `T-W3-02` · `A12 / V14` |
| **`CommerceDiagnosticsDTO`** | **A08c** | **查算分离**：后端直出经营指标数值，前端严禁自算 ROI/毛利率，`missing` 严格渲染 `"-"` | `T-W3-03` · `A13 / V15` |
| **`MarketInsightItemDTO`** | **A08d** | 证据分级枚举（`high_confidence \| supported_by_cases \| speculative \| conflict`）与 `occurrenceRefs` 来源高亮锚点 | `T-W3-03` · `A13 / V16` |
| **`ContentReviewReportDTO`** | **23** | 合规风险分级、条目明细、未收 `revisionId` 一律显示「状态待核定」 | `T-W3-04` · `A14 / V17` |

---

## 3. Layer 0–7 全量屏号 ↔ 仓库源码模块 ↔ Wave 0–4 票据映射表（148 屏）

> 改写阶段标注：**`[前端先行]`** ｜ **`[依赖后端新 DTO]`** ｜ **`[前后端联调]`**

### Layer 0 · 公共交互规范屏（1 屏，82；按钮与加载态规范合并于 Layer 0 控件矩阵规范板）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **82** 确认弹窗与撤销提示条 | `product/app/desktop/ui/` | 二次确认模态与撤销倒计时 Toast（复用 `OperationStepReceipt` / 撤销写回门禁） | `T-W0-02` | `A2 / V2` | `[前端先行]` |

### Layer 1 · 启动、引导与主入口（10 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **01** 登录 | `product/app/desktop/login-page.tsx` | `idle \| submitting \| auth_error`；账号登录与本机试用身份分流 | `T-W1-01` | `A4 / V5` | `[前后端联调]` |
| **01b** 启动安全门控（数据根归属维护与校验失败） | `[待新增] product/app/desktop/client/startup-security-gate-modal.tsx` + `main/` | `owner_mismatch`（三选一：`confirmBind \| pickEmptyDir \| cancelAndQuit`）\| `keychain_unseal_failed`（硬拒绝，禁静默接管） | `T-W1-01` | `A4 / V5` | `[依赖后端新 DTO]` |
| **02** 首次引导 | `product/app/desktop/first-run-frame.tsx` | 引导步进状态、默认工作区初始化契约 | `T-W1-01` | `A4 / V5` | `[前端先行]` |
| **03** 新建任务 | `product/app/desktop/desktop-home-content.tsx` | `KnowledgeSelectionIntent`、`selectedSkillIds`（已选择≠已加载）、待关注事项列表 | `T-W1-03` | `A6 / V6` | `[前后端联调]` |
| **03c** 新建任务（标准 · 稳重主题对照） | `product/app/desktop/desktop-home-content.tsx` | `sage` 标准·稳重三元主题对照下的首页与新建任务基准态 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **03b** 首页未配置模型凭证引导态 | `product/app/desktop/desktop-home-content.tsx`（内嵌 `CredentialGuideCard`） | `idle \| verifying \| verified \| auth_failed`；写入系统钥匙串 + 连通性探测 | `T-W1-02` | `A5 / V5` | `[依赖后端新 DTO]` |
| **04** 新任务模板库 | `product/app/desktop/composer/` | 模板分类、行业模板元数据与预填参数契约 | `T-W1-03` | `A6 / V6` | `[前端先行]` |
| **A04b** Composer 斜杠命令与高阶参数浮层 | `product/app/desktop/composer/` | 技能/工作流/参数命令索引 + `KnowledgeSelectionIntent` | `T-W1-03` | `A6 / V6` | `[前端先行]` |
| **26** 全局搜索 | `product/app/desktop/knowledge/monitor-and-search-pages.tsx` | `⌘K` 跨任务/专家/知识库/工作流混合检索 DTO（带来源分组） | `T-W1-04` | `A7 / V7` | `[前后端联调]` |
| **83** 四类通用异常态 | `product/app/desktop/ui/` | `empty \| network_error \| permission_denied \| rate_limited` 标准恢复出口 | `T-W1-04` | `A7 / V7` | `[前端先行]` |

### Layer 2 · 会话执行与人机协同（26 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **A05** 会话报价卡（待确认） | `product/app/desktop/session/` | `quote_pending \| confirmed`；预估 credits（`tabular-nums`） | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **A05b** 会话报价卡（余额不足） | `product/app/desktop/session/` | `insufficient_credits`；真实可用额度与加购跳转外链 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **A05c** 工作流三步商品确认报价卡（用户情绪分析样板） | `[待新增] product/app/desktop/session/sentiment-quote-card.tsx` | 三步确认（ASIN/变体清洗 → `<30` 条有效评论提醒 → 200 credits 占位价/内测免扣/非内测「准备中」实色禁用） | `T-W3-01` | `A12 / V13` | `[依赖后端新 DTO]` |
| **DS1-A6a** 企业报价卡（成员共享额度用完） | `product/app/desktop/session/` | `enterprise_quota_exhausted`；成员视角提示联系企业管理员分配额度 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **DS1-A6b** 企业报价卡（成员遇企业余额不足） | `product/app/desktop/session/` | `enterprise_balance_insufficient`；成员视角提示企业账户余额不足与只读兜底 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **DS1-A6c** 企业报价卡（管理员余额不足与无席位共享） | `product/app/desktop/session/` | `admin_balance_insufficient \| no_seat_shared`；管理员视角引导官网加购或切换个人计费 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **A06** 会话 Plan Card 计划与步骤编辑态 | `product/app/desktop/session/session-plan-card.tsx` | `draft \| editing \| approved`；步骤增删改与依赖声明 DTO | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **A06b** 会话内工作流上传与补充输入 | `product/app/desktop/session/` | 动态表单 Schema、附件校验与补充参数提交契约 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **A07** 会话运行中 | `product/app/desktop/session/` | `running \| streaming \| waiting_tool`；检索轨迹与权限交集计数提示（「有 1 条你无权查看的依据」） | `T-W3-02` | `A12 / V14` | `[前后端联调]` |
| **A07b** 会话运行中取消后 | `product/app/desktop/session/` | `cancelled`；已消耗 credits 与部分产物保留契约 | `T-W3-02` | `A12 / V14` | `[前后端联调]` |
| **A07c** 会话 ActionDock 高危审批与澄清提问态 | `product/app/desktop/session/session-action-dock.tsx` | `high_risk_approval \| clarify_question`；高危写回/外发二次确认与 `revisionId` 门禁 | `T-W3-02` | `A12 / V14` | `[依赖后端新 DTO]` |
| **A07d** 会话多专家并行子运行态 | `[待新增] product/app/desktop/session/parallel-subruns-panel.tsx` | 子任务状态数组 `queued \| running \| done \| failed`（`tabular-nums` 耗时） | `T-W3-02` | `A12 / V14` | `[依赖后端新 DTO]` |
| **A07e** 会话首次连接店铺跳转引导态（WP8.2） | `[待新增] product/app/desktop/session/first-connector-guide-card.tsx` | 暖白引导卡跳转连接器完成只读授权（不在会话内嵌弹窗），回流顶部「已就绪 · 点击返回原会话继续执行」 | `T-W2-03` | `A10 / V11` | `[依赖后端新 DTO]` |
| **A08** 会话审核报告与交付 | `product/app/desktop/session/` | `pending_review \| delivered`（未收 `revisionId` 一律显示「状态待核定」；**物理无执行台账入口**） | `T-W3-04` | `A14 / V17` | `[依赖后端新 DTO]` |
| **A08b** 会话输出契约与行动接缝 | `[待新增] product/app/desktop/session/output-contracts-panel.tsx` | 消费 `DiagnosticAction`；结构化交付物契约与下游派发 | `T-W3-02` | `A12 / V14` | `[依赖后端新 DTO]` |
| **A08c** 独立站经营诊断卡（查算分离） | `[待新增] product/app/desktop/session/commerce-diagnostics-card.tsx` | 消费 `CommerceDiagnosticsDTO`；查算分离，`missing` 严格输出 `"-"` | `T-W3-03` | `A13 / V15` | `[依赖后端新 DTO]` |
| **A08d** 市场洞察证据分级与来源高亮 | `[待新增] product/app/desktop/session/market-insights-card.tsx` | 消费 `MarketInsightItemDTO`（`high_confidence \| supported_by_cases \| speculative \| conflict` + `occurrenceRefs`） | `T-W3-03` | `A13 / V16` | `[依赖后端新 DTO]` |
| **A08e** 工作流三件交付、样本三档与律衡复核门禁页 | `[待新增] product/app/desktop/session/sentiment-delivery-gate.tsx` | 三件标准产物 + 样本三档真实结算（`≥50` / `30–49` / `≤29` 100% 解冻）+ 5 专家接力 + 律衡未复核前实色禁用「复制草稿/导出文件」；**物理无执行台账入口** | `T-W3-04` | `A14 / V17` | `[依赖后端新 DTO]` |
| **A08f** 会话确定性业务核算卡（四大跨境核算器契约） | `[待新增] product/app/desktop/session/deterministic-calculators-card.tsx` | 四大确定性核算器后端直出十进制卡片（公式版本戳 + 右对齐 `tabular-nums`，禁前端自算）+ 缺必填参数诚实琥珀色弃权态（「无法计算 · 缺少必填依据」） | `T-W3-03` | `A13 / V15` | `[依赖后端新 DTO]` |
| **A09** 会话申诉弹窗 | `product/app/desktop/session/` | 申诉原因分类、举证附件与 3 天内 credits 退还申请提交 DTO | `T-W3-05` | `A14 / V18` | `[前后端联调]` |
| **A10a** 会话 Side-Chat 侧边追问抽屉 | `product/app/desktop/session/` | 局部上下文引用锚点与独立追问对话流 | `T-W3-02` | `A12 / V14` | `[前后端联调]` |
| **A10b** 会话 · 申诉中 | `product/app/desktop/session/` | `appealing \| appeal_approved \| appeal_rejected` 实时工单状态 | `T-W3-05` | `A14 / V18` | `[前后端联调]` |
| **A11** 会话伴生浏览器实时预览面板 | `[待新增] product/app/desktop/session/companion-browser-pane.tsx` | 受控浏览器沙箱 URL、操作日志与人工接管切换态 | `T-W3-05` | `A14 / V18` | `[依赖后端新 DTO]` |
| **A12** 会话断网只读、未落盘保底与重试态 | `[待新增] product/app/desktop/session/offline-resilience-banner.tsx` | `offline_readonly \| local_draft_unsaved \| retrying`；本地草稿保底提示 | `T-W3-05` | `A14 / V18` | `[依赖后端新 DTO]` |
| **14** 本月额度已用完 | `product/app/desktop/session/` | `quota_exhausted`；阻断新运行并引导至用量/加购 | `T-W3-01` | `A12 / V13` | `[前后端联调]` |
| **23** 内容审核结果卡 | `product/app/desktop/session/` | 消费 `ContentReviewReportDTO`；风险项分级与放行/驳回动作契约 | `T-W3-04` | `A14 / V17` | `[前后端联调]` |

### Layer 3 · 工作流转与工作区（20 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **A01** 工作流 | `product/app/desktop/extensions/` | 已启用/我的工作流列表、Store 10 类筛选、Zone 0 状态舱、零红点角标 | `T-W4-01` | `A15 / V19` | `[前端先行]` |
| **A01b** 工作流 › 市场 | `product/app/desktop/market/` | 市场工作流目录、分类筛选与安装状态 | `T-W4-01` | `A15 / V19` | `[前后端联调]` |
| **A01c** 市场工作流详情抽屉 | `product/app/desktop/market/` | 400px 抽屉；权限声明、示例输入输出与一键安装 | `T-W4-01` | `A15 / V19` | `[前后端联调]` |
| **A02** 详情抽屉（工业级内容审核） | `product/app/desktop/extensions/` | 工作流运行参数、关联技能/连接器与立即运行入口 | `T-W4-01` | `A15 / V19` | `[前后端联调]` |
| **A02b** 详情抽屉（展开全部区块） | `product/app/desktop/extensions/` | 全部 SOP 步骤、触发条件与权限明细展开态 | `T-W4-01` | `A15 / V19` | `[前端先行]` |
| **A02c** 详情抽屉 › 接入其他 AI 工具（已复制） | `product/app/desktop/extensions/` | 外部命令行接入片段生成与剪贴板复制反馈 | `T-W4-01` | `A15 / V19` | `[前端先行]` |
| **A03** 详情抽屉（筹备中 · 商品分镜） | `product/app/desktop/extensions/` | `upcoming` 筹备中实色禁用态（禁 `opacity`）与预约提醒 | `T-W4-01` | `A15 / V19` | `[前端先行]` |
| **15** 进行中总览 | `product/app/desktop/session/` | 运行中/待审批/排队中任务汇总 + Zone 0 状态舱 | `T-W4-02` | `A15 / V19` | `[前端先行]` |
| **15b** 全部任务列表 | `product/app/desktop/session/all-tasks-page.tsx` | 全量历史与进行中任务筛选、侧栏「全部任务」高亮态 | `T-W4-02` | `A15 / V19` | `[前端先行]` |
| **A22/A22b** 进行中 · 工作流任务与交付状态 | `product/app/desktop/session/` | 工作流批跑实例进度、交付物状态与失败重试 | `T-W4-02` | `A15 / V19` | `[前后端联调]` |
| **21** 多专家编排视图 | `[待新增] product/app/desktop/session/multi-expert-orchestration-view.tsx` | 专家协作 DAG / 阶段流转与子任务依赖状态 | `T-W4-02` | `A15 / V19` | `[依赖后端新 DTO]` |
| **48** 收件（待我决定） | `product/app/desktop/inbox/` | 高危审批/澄清/自动化阈值触发待办收件箱 + Zone 0 状态舱 | `T-W4-03` | `A15 / V19` | `[前后端联调]` |
| **48b** 收件渠道配置抽屉 | `[待新增] product/app/desktop/inbox/inbox-channels-drawer.tsx` | 400px 抽屉；飞书 / 企微 / 文件通道绑定与启停契约 | `T-W4-03` | `A15 / V19` | `[依赖后端新 DTO]` |
| **61** 通知中心 | `product/app/desktop/inbox/` | 系统通知（含自动化样本不足免扣费通知）、审批结果与已读状态 | `T-W4-03` | `A15 / V19` | `[前后端联调]` |
| **54** 成果 | `product/app/desktop/session/deliverables-asset-library.tsx` | 交付成果归档列表、筛选 + Zone 0 状态舱 | `T-W4-04` | `A15 / V20` | `[前端先行]` |
| **55** 成果预览 | `product/app/desktop/session/deliverables-asset-library.tsx` | 文档/表格/报告预览、导出与沉淀为自动化入口 | `T-W4-04` | `A15 / V20` | `[前后端联调]` |
| **55b** 内置表格交付隔离审查窗（单元格级 Diff 与红线核验） | `[待新增] product/app/desktop/session/excel-diff-panel.tsx` | 独立审查窗：毛利率/保本 ROAS 红线核验条 + 文件指纹徽标 + 单元格级数值/公式 Diff + 确认写回本地 | `T-W4-04` | `A15 / V20` | `[依赖后端新 DTO]` |
| **16** 工作区总览 | `product/app/desktop/workspace/` | 工作区卡片聚合、本地绑定路径与活跃任务统计 | `T-W4-05` | `A16 / V20` | `[前端先行]` |
| **16b** 工作区详情与规则编辑 | `product/app/desktop/workspace/` | 工作区规则（SOP/默认知识库）与 Tab 切换（含文件下钻） | `T-W4-05` | `A16 / V20` | `[前后端联调]` |
| **16c** 工作区文件下钻与撤销写回堆栈 | `[待新增] product/app/desktop/workspace/workspace-files-undo-page.tsx` | 经校验本地绝对路径目录树 + 撤销写回快照堆栈（diff 预览 / 一键回滚） | `T-W4-05` | `A16 / V20` | `[依赖后端新 DTO]` |

### Layer 4 · 专家、知识与自动化（12 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **27** 专家目录 | `product/app/desktop/experts/` | 统一承接「53 位跨境主题专家 + 自建/团队专家」+ Zone 0 状态舱 | `T-W4-06` | `A16 / V20` | `[前端先行]` |
| **28** 专家团队 | `product/app/desktop/experts/` | 团队编排模板、默认协作顺序与团队启停 | `T-W4-06` | `A16 / V20` | `[前后端联调]` |
| **32** 新建专家向导 | `product/app/desktop/experts/` | 第 1–3 步：身份定位、主题头像与岗位 SOP 职责 | `T-W4-06` | `A16 / V20` | `[前端先行]` |
| **32b** 新建专家向导（能力组装与第 6 步测试验证） | `[待新增] product/app/desktop/experts/create-expert-assembly.tsx` | 第 4–6 步：默认知识库 + 声明取用技能/连接器 + 沙箱测试验证 | `T-W4-06` | `A16 / V20` | `[依赖后端新 DTO]` |
| **33** 专家资料与协作网络 | `product/app/desktop/experts/` | 三元组装边界（岗位 SOP + 默认知识库 + L3 已验证技能） | `T-W4-06` | `A16 / V20` | `[前后端联调]` |
| **39** 知识中心 | `product/app/desktop/knowledge/` | 消费 `KnowledgeOwnershipScope`[6层] & `ExternalSourceRange` & `OperationStepReceipt`；未知文档数统一显示「未知」 | `T-W2-04` | `A11 / V12` | `[前后端联调]` |
| **39b** 外部知识库创建与资料范围编辑弹窗 | `[待新增] product/app/desktop/knowledge/external-knowledge-modal.tsx` | 2A 六层归属单选（权限不向上冒）正交分离 2B 外部范围（整连/指定容器）；五态校验 | `T-W2-04` | `A11 / V12` | `[依赖后端新 DTO]` |
| **41** 知识图谱 | `product/app/desktop/knowledge/` | 实体关联拓扑与检索命中路径可视化 | `T-W2-04` | `A11 / V12` | `[前后端联调]` |
| **42** 知识中心 › 授权范围 | `product/app/desktop/knowledge/` | 六层归属交集判定 + 诚实权限交集计数提示（「有 1 条你无权查看的依据」） | `T-W2-04` | `A11 / V12` | `[依赖后端新 DTO]` |
| **56** 成果沉淀为自动化规则 | `[待新增] product/app/desktop/automation/deliverable-to-automation-modal.tsx` | **C7 裁定**：物理无单次费用上限；默认频率「每月」（切高频且 `<30` 条温提示）；监控阈值选填且默认留空；关联工作流互跳 | `T-W4-07` | `A16 / V21` | `[前后端联调]` |
| **57** 自动化 | `product/app/desktop/automation/` | 结果三路分流回执（正常存成果 / 触发阈值推收件 / 样本不足仅记历史且未扣费）+ 工作流互跳 + Zone 0 | `T-W4-07` | `A16 / V21` | `[前后端联调]` |
| **58** 自动化运行历史与规则详情 | `product/app/desktop/automation/` | 运行历史三路分流回执（`tabular-nums`）、无预算上限字段、工作流详情双向互跳 | `T-W4-07` | `A16 / V21` | `[前后端联调]` |

### Layer 5 · 扩展生态与能力市场（21 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **A14** 扩展管理 › 扩展包 | `product/app/desktop/extensions/` + `knowledge/monitor-and-search-pages.tsx` | 顶部收敛为「市场/扩展包/连接器/技能」；仅展示「Sage 官方源」+ 安静「待重启生效」条 + Zone 0 | `T-W2-01` | `A8 / V8` | `[前端先行]` |
| **A14b / A14c** 扩展管理 › 扩展包刷新失败 / 工作流刷新失败 | `product/app/desktop/extensions/` | 扩展管理三位置失败态（本地列表刷新失败、错误摘要与重试入口） | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A16** 扩展包详情抽屉（已安装） | `product/app/desktop/extensions/` | 400px 扁平分段；声明 5 大受控扩展点与贡献能力清单 +「配置修改需重启生效」 | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A16b** 扩展包卸载影响确认与单步操作恢复 | `[待新增] product/app/desktop/extensions/plugin-uninstall-recovery.tsx` | 卸载前置影响面 + 消费 `OperationStepReceipt`（`partial_success` / `timeout_unknown` / 后台持久化） | `T-W2-01` | `A8 / V9` | `[依赖后端新 DTO]` |
| **A20** 扩展管理 › 市场 › 扩展包 | `product/app/desktop/market/` | 仅展示「Sage 官方源」，可安装仅列未安装项（直接安装不弹窗），样板：`BrowserSkill` / `ModLens` | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A20b / A21b** 市场扩展包安装失败 / 详情抽屉安装失败 | `product/app/desktop/market/` | 市场列表与 400px 抽屉安装失败态（保留错误码、回退安全态与重试） | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A20c** 扩展管理 › Store 接入计划核验与四态回执抽屉（ADR-0687） | `[待新增] product/app/desktop/market/store-install-plan-drawer.tsx` | 400px 抽屉；计划码与快照指纹锁（确认前零本地写入）+ 五类归口对照 + 四态回执（`success/failed/pending_restart/unknown`）与七维门禁（含 `partial_blocked` 诚实提示） | `T-W2-01` | `A8 / V9` | `[依赖后端新 DTO]` |
| **A21** 市场扩展包详情抽屉（未安装） | `product/app/desktop/market/` | 400px 抽屉；`BrowserSkill（网页浏览增强）` 受控扩展点声明与一键安装 | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A01p** 扩展管理 › 市场空态占位（四期前） | `product/app/desktop/market/` | 市场未开放期标准引导占位态 | `T-W2-01` | `A8 / V8` | `[前端先行]` |
| **DS1-B1a / DS1-B1b** Store 连接中（加载态）/ Store 不可达错误态 | `product/app/desktop/market/` | Store 接入加载骨架与不可达离线兜底（保留已安装只读浏览） | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **DS1-B2a / DS1-B2b** Store 会话只读回退 / 市场空态不可用 | `product/app/desktop/market/` | 会话失效或市场服务降级时的只读回退与诚实空态说明 | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **DS1-B4** 工作流目录不可用错误态 | `product/app/desktop/market/` | 工作流市场目录拉取失败时的降级提示与重试入口 | `T-W2-01` | `A8 / V8` | `[前后端联调]` |
| **A17** 扩展管理 › 连接器 | `product/app/desktop/extensions/` + `knowledge/monitor-and-search-pages.tsx` | 消费 `ConnectorInstanceDTO`；6 大系统分类 + 置顶「我的连接」多店铺共存 + 权限档位 + 四态真值 | `T-W2-02` | `A9 / V10` | `[依赖后端新 DTO]` |
| **A18** 连接器详情抽屉 | `product/app/desktop/extensions/` | 消费 `ConnectorInstanceDTO` & `OperationStepReceipt`；4 段扁平详情 +「断开并撤销授权」影响面确认 | `T-W2-02` | `A9 / V10` | `[前后端联调]` |
| **A18b** 连接配置、授权与分步反馈 | `[待新增] product/app/desktop/extensions/connector-config-modal.tsx` | 消费 `ConnectorInstanceDTO`；「添加连接」+ 权限档位（`只读 / 写草稿`）+ 参数/授权/探测分步反馈 | `T-W2-02` | `A9 / V10` | `[依赖后端新 DTO]` |
| **A15** 扩展管理 › 技能 | `product/app/desktop/extensions/` + `knowledge/monitor-and-search-pages.tsx` | 仅 L3 显克制「已验证」徽章；专家归属标注；无正文技能呈实色灰底禁用态 | `T-W2-03` | `A10 / V11` | `[前后端联调]` |
| **45** 技能详情抽屉 | `product/app/desktop/extensions/` | 400px 抽屉；L3「已验证」背书、专家归属与依赖连接器说明 | `T-W2-03` | `A10 / V11` | `[前后端联调]` |

### Layer 6 · 账号、设置与企业治理（28 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心状态枚举与必须消费的真实后端契约 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **25 / 25b** 侧栏账号浮层与实时用量浮层 | `product/app/desktop/desktop-sidebar-shell.tsx` | 账号切换、设置直达、实时 credits 消耗（`tabular-nums`） | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **A13 / 65** 用量与账单 / 加购（跳转官网） | `product/app/desktop/settings/` | 月度账单、流水明细、官网支付外链与回调刷新 | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **DS1-A2 / DS1-A3 / DS1-A4** 计费账户新手引导 / 切换确认 / 切换器 | `product/app/desktop/settings/` | 计费账户开通引导、多账户切换二次确认与切换器浮层（`tabular-nums`） | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **DS1-A5a / DS1-A5b / DS1-A5c** 计费账户不可用 / 降级只读 / 无可用账户 | `product/app/desktop/settings/` | 计费网关异常、降级只读回退与零可用账户诚实引导（侧栏锁定「账号与设置」） | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **DS1-B3a / DS1-B3b / DS1-B5** 登录与账号异常 A/B / 计费同步离线只读 | `product/app/desktop/settings/` | 凭证失效、会话过期权限受限及离线状态下计费同步只读保护 | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **74** 设置 › 个人资料 | `product/app/desktop/settings/` | 用户头像、昵称、时区与账号绑定信息 | `T-W4-08` | `A16 / V21` | `[前端先行]` |
| **68 / 68b** 设置与外观 / 主题切换实时预览 | `product/app/desktop/settings/` | **5 套三元主题**（`fashion-editorial` 默认 + 4 套明暗共 10 种表面）+ 动态字号与切换后即时预览态 | `T-W4-08` | `A16 / V21` | `[前端先行]` |
| **75 / 71 / 72** 通知与勿扰 / 长期记忆 / 快捷键 | `product/app/desktop/settings/` | 桌面通知分级、长期记忆条目管理、快捷键冲突检测 | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **70 / 76 / 69** 模型偏好 / 工具目录 / 安全设置 | `product/app/desktop/settings/` | 模型路由与钥匙串凭证、运行时工具目录、在线设备与数据锁 | `T-W4-08` | `A16 / V21` | `[前后端联调]` |
| **77 / 79 / 80 / 81** 企业策略 / 成员 / 额度 / 离职交接 | `product/app/desktop/settings/`（`81` `[待新增] enterprise-offboarding-page.tsx`） | **公司 → 组织域 → 成员 → 原子层权限** 四级树、配额分配与离职资产交接 | `T-W4-09` | `A16 / V21` | `[依赖后端新 DTO]` |
| **73 / 78** 帮助与诊断 / 关于 Sage 与更新 | `product/app/desktop/settings/` | 一键导出脱敏诊断包（原始错误码仅落诊断包，零明文密钥）与版本更新 | `T-W4-09` | `A16 / V21` | `[前后端联调]` |

### Layer 7 · 深色、主题矩阵与窄窗适配（30 屏）

| 唯一 Screen ID 与屏名 | 对应仓库目录 / 主文件 (`apps/sage-shell/src/...`) | 核心验证目标与工程约束 | Wave 0–4 研发票据 | 验收编号 | 改写阶段 |
| --- | --- | --- | --- | --- | --- |
| **98** 深色模式任务详情 | `product/app/desktop/session/` | 深色语义 Token 对比度 ≥ WCAG 2.2 AA，零暗角反色边框 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **98b** 深色模式 ActionDock 高危审批 | `product/app/desktop/session/session-action-dock.tsx` | 深色下高危审批 Dock 二次确认态与 `revisionId` 门禁 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **99** 深色模式设置 › 个人资料与用量 | `product/app/desktop/settings/` | 深色下个人资料、用量进度条（`tabular-nums`）与实色禁用态 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **98-S1** 深色 · 会话输出契约与行动接缝 | `product/app/desktop/session/` | 深色下 `DiagnosticAction` 结构化输出契约与下游派发 | `T-W3-03` | `A13 / V15` | `[前端先行]` |
| **98-S2** 深色 · 独立站经营诊断卡（查算分离） | `product/app/desktop/session/` | 深色下 `CommerceDiagnosticsDTO` 查算分离，`missing` 严格输出 `"-"` | `T-W3-03` | `A13 / V15` | `[前端先行]` |
| **98-S3** 深色 · 市场洞察证据分级与来源高亮 | `product/app/desktop/session/` | 深色下 `MarketInsightItemDTO`（`high_confidence`–`conflict` + 来源锚点） | `T-W3-03` | `A13 / V16` | `[前端先行]` |
| **98-S4** 深色 · 内容审核结果卡 | `product/app/desktop/session/` | 深色下 `ContentReviewReportDTO` 风险分级与「状态待核定」兜底 | `T-W3-04` | `A14 / V17` | `[前端先行]` |
| **98-S5** 深色 · 会话内上传与补充输入（1024 窄屏） | `product/app/desktop/session/` | 深色 + 1024px 窄屏下工作流上传与动态 Schema 表单不溢出 | `T-W3-01` | `A12 / V13` | `[前端先行]` |
| **98-E1** 深色 · 工作流详情抽屉（展开全部） | `product/app/desktop/extensions/` | 深色 400px 抽屉扁平分段与工作流全部参数展开 | `T-W2-01` | `A8 / V8` | `[前端先行]` |
| **98-E2** 深色 · 扩展包详情抽屉（已安装） | `product/app/desktop/extensions/` | 深色 400px 抽屉扁平分段、5 大受控扩展点与能力清单 | `T-W2-01` | `A8 / V8` | `[前端先行]` |
| **98-E3** 深色 · 连接器详情抽屉 | `product/app/desktop/extensions/` | 深色 400px 抽屉下多店铺实例摘要与撤销影响面确认 | `T-W2-02` | `A9 / V10` | `[前端先行]` |
| **98-E4** 深色 · 技能详情抽屉 | `product/app/desktop/extensions/` | 深色 400px 抽屉下 L3「已验证」徽章与无正文实色禁用态 | `T-W2-03` | `A10 / V11` | `[前端先行]` |
| **T01** 主题对照 › 标准 · 稳重 (`sage`) | `product/app/desktop/ui/` | 默认浅色三元主题 Token 与 Zero Box-in-Box 基准 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T02** 主题对照 › 新锐 · 电光 (`sharp-electric`) | `product/app/desktop/ui/` | 浅色电光主题下高对比度强调色与 4px 胶囊底线 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T03** 主题对照 › 舒适 · 易读 (`comfortable-legible`) | `product/app/desktop/ui/` | 浅色舒适主题下宽松行高与阅读对比度 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T04** 主题对照 › 极简 · 专注 (`minimal-focus`) | `product/app/desktop/ui/` | 浅色极简主题下低干扰表面层级与实色禁用态 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T05** 动态字号 › 超大号 (`x-large 13–34px`) | `product/app/desktop/ui/` | `13–34px` 动态字号下卡片、标签、表格列不折行不截断 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T06** 深色对照 › 标准 · 稳重 (`sage dark`) | `product/app/desktop/ui/` | 默认深色三元主题表面层级与 Inverted-Border Ban | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T07** 深色对照 › 新锐 · 电光 (`sharp-electric dark`) | `product/app/desktop/ui/` | 深色电光主题下主 CTA 与状态徽章对比度 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T08** 深色对照 › 舒适 · 易读 (`comfortable-legible dark`) | `product/app/desktop/ui/` | 深色舒适主题下长文本阅读与引用高亮 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **T09** 深色对照 › 极简 · 专注 (`minimal-focus dark`) | `product/app/desktop/ui/` | 深色极简主题下无边框分界与焦点可见性 | `T-W0-03` | `A3 / V4` | `[前端先行]` |
| **101** 窄窗口 1024 任务详情 | `product/app/desktop/desktop-sidebar-shell.tsx`、`session/` | 1024px 宽度下侧栏与主区比例稳定，零横向溢出 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **A04** 详情抽屉浮层（1024 窄窗口） | `product/app/desktop/extensions/` | 1024px 宽度下 400px 详情抽屉自动转为浮层覆盖 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **104** 极窄窗口 800 任务详情 | `product/app/desktop/desktop-sidebar-shell.tsx`、`session/` | 800px 宽度下侧栏自动折叠为 **52px 图标栏**，任务流完整可读 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **105** 极窄窗口 800 ActionDock 与并行子运行 | `product/app/desktop/session/` | 800px 下高危审批 Dock 与并行子运行卡片纵向堆叠无遮挡 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **106** 极窄窗口 800 设置与企业管理 | `product/app/desktop/settings/` | 800px 下设置内嵌导航折叠与成员/额度表格响应式排布 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **107** 极窄窗口 800 会话输出契约与行动接缝 | `product/app/desktop/session/` | 800px 下 `DiagnosticAction` 输出契约卡片自适应折行 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **108** 极窄窗口 800 独立站经营诊断卡 | `product/app/desktop/session/` | 800px 下经营指标网格自适应重排，数字 `tabular-nums` 不截断 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **109** 极窄窗口 800 市场洞察证据分级与来源高亮 | `product/app/desktop/session/` | 800px 下证据分级徽章与来源锚点完整可点 | `T-W0-01` | `A1 / V1` | `[前端先行]` |
| **110** 极窄窗口 800 内容审核结果卡 | `product/app/desktop/session/` | 800px 下内容审核风险条目与放行/驳回动作不溢出 | `T-W0-01` | `A1 / V1` | `[前端先行]` |

---

## 4. C1–C9 终审裁定摘要与五条一票否决红线

### C1–C9 终审裁定速查
- **C1 壳层与分类收敛**：侧栏「工作（工作流→进行中→收件→成果）」与「资源（专家→知识中心→扩展→自动化）」拓扑锁定；扩展管理顶部收敛为「市场 / 扩展包 / 连接器 / 技能」，彻底移除「智能体」。
- **C2 启动门控与凭证引导**：`01b` 三选一确认与钥匙串硬拒绝兜底；`03b` 复用首页骨架，凭证仅入系统钥匙串。
- **C3 扩展包官方源与单步恢复**：仅展示「Sage 官方源」（`BrowserSkill` / `ModLens`，零 `Univer Office`），`A16b` 完整覆盖 `partial_success` / `timeout_unknown` / 后台持久化。
- **C4 连接器 6 类、多店铺与同步撤销**：6 大系统分类 + 置顶「我的连接」多店铺共存与权限档位 + `A18`「断开并撤销授权」影响面确认。
- **C5 技能 L3 认证与实色禁用**：仅 L3 顶级评测技能显克制「已验证」徽章（无 `L0/L1/L2`），无正文技能呈实色灰底禁用态，`已选择 ≠ 已加载`。
- **C6 种子工作流下单前确认与去台账红线**：`A05c` 三步确认（ASIN 变体 / `<30` 条温提示 / 200 credits 与内测免扣）；`A08` 与 `A08e` **物理无任何「查看执行台账」入口**；`A08e` 呈现样本三档真实结算与「律衡」合规硬门禁（未复核前实色禁用复制/导出）。
- **C7 自动化无预算上限与三路分流**：`56` **物理删除“单次费用上限”输入框**，默认频率「每月」，监控阈值选填默认留空；`57 / 58` 体现结果三路分流回执与工作流双向互跳。
- **C8 知识中心六层归属正交模型**：`39 / 39b / 42` 升级为 6 层单选归属（`我的 / 组织 / 业务域 / 业务场景 / 公司 / Sage 知识包` 权限不向上冒）正交分离动态外部范围，未知文档数统一显示「未知」；`A07 / 42` 交集命中无权资料仅报计数「有 1 条你无权查看的依据」。
- **C9 A3 禁用词清零与表格隔离审查**：全仓卖家可见主 UI 绝对清零 13 个内部工程术语（`MCP`、`BVS`、`design_only`、`Playbook`、`Host`、`DSH`、`Harness`、`Provider`、`generation`、`requestId`、`connectionId`、`data_achieve`、`Apify`）；`55b` 隔离审查窗完成毛利率/保本 ROAS 红线核验与单元格级 Diff 写回。

### 五条前后端接线一票否决红线
1. **状态真相分离（Zero Optimistic Conflation）**：严禁混淆 `已选择 ≠ 已加载`、`已保存 ≠ 待重启生效`、`已验证 ≠ 已查询`；未收到后端真实 `revisionId` 前一律显示「状态待核定」。
2. **查算分离（Read-Calculate Separation）**：经营诊断与账单统计必须直接消费后端 DTO 数值，`missing` 严格渲染 `"-"`，禁止前端自算或渲染为 `0`。
3. **原子层权限交集判定**：六层归属权限不向上冒；授权失效或容器不可访问时显式标注 `无法访问 / 失效`，禁止静默回退宽查。
4. **零内部工程术语泄露与零明文密钥落盘**：A3 13 个禁用词全仓主 UI 为 0；所有密钥仅写入系统钥匙串。
5. **工艺门禁（Craft Static Gate）**：全仓强制执行 Zero Box-in-Box、Inverted-Border Ban、4px 胶囊底线、数字等宽（`tabular-nums`）与实色禁用态（禁 `opacity-*`）。
