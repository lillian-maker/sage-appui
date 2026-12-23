# 03 · Code 向 PRD1 对齐与双版原型合入增量影响评估

- **生成时间**: 2026-12-23 18:23:01
- **评估目标**: 当产品/设计团队最终拍板融合 **PRD1（UI 精修 + 9 屏补充状态）** 与 **PRD2（Wave 8 架构 + `A08f`/`A20c` + 53 专家规范）** 时，评估当前基于 PRD2 编写的 `Sanbao` (`upstream/main 6193a993`) 代码的复用率、全局收敛杠杆与新增工作量。

## 1. 可零成本直接复用模块（现状代码已天然契合 PRD1 或双版共同优势）

| 模块 / 能力 | Sanbao 现状代码资产 | 与 PRD1 / PRD2 的融合评估 |
| :--- | :--- | :--- |
| **主题与圆角体系** | `product/theme-tokens.ts:115,290` (`fashion-editorial = 10px`, `sage = 14px`) + `46` 键完整三元Token | **100% 无需改动**！代码早已与 PRD1 正确的圆角方向一致（只需将 PRD2 的 `sage-craft.css` 修正对齐） |
| **开关控件 `role="switch"`** | 全量 30 处开关统一为 `36×22px (b=1px)` | **100% 复用**！已与 PRD1 的 `40/40` `36×22px` 标本一致 |
| **53 席专家标准目录 & 禁用词安全护栏** | `expert-registry.generated.ts` + `sanitizeDisplayDataRoot` | **保留 PRD2 / 代码现状**，无需退回 PRD1 的「林溪」或 `/Users/` 路径 |
| **148 屏状态契约底座 & 计算器算子** | `domain/evo-contracts.ts` + `DeterministicCalculatorCard.tsx` + `access-plan-pairing-drawer.tsx` | **直接继承** PRD2 + 代码已有架构，反哺合并进 PRD1 工程总表 |

## 2. 全局单点收口组件清单（改动 `<=5` 个共享文件即可抹平数百处跨页像素差异）

| 全局组件 / 样式收口点 | 目标文件 | 一次改动影响的画板范围 | 预计降低全仓像素差与工时 |
| :--- | :--- | :--- | :--- |
| **1. `PageHeader` 内联 Zone 0 状态舱** | `desktop/ui/page-header.tsx` + `desktop/page.tsx:486` + `styles-v2-shell.ts:15-20` | 取消非欢迎页固定 `42px .shell-topline`，内联至 11 核心列表页 Header 右侧 & 消除 `70` 按钮遮挡 | 覆盖 **93+** 屏，直接消除 `42px` 纵向系统错位（主区 `diffPct` 预计降 **4–8%**） · **0.5 天** |
| **2. 侧栏 `AccountEntry` & `UsageEntry` 收口** | `desktop/ui/sidebar-account-entry.tsx:183-188` + `desktop/desktop-sidebar-shell.tsx:520-524` | 将 `aria-haspopup="dialog"` 改回 `"menu"`；按定稿统一头像（`L`/`李`）与文案（`账户与设置`/`账号与设置` + `本期已用 1,180 credits`）；决定是否将 `UsageEntry` 折叠进账户菜单 | 覆盖 **143** 屏左下角区域（侧栏 `diff` 从 `10–14%` 降至 **<2%**） · **0.5 天** |
| **3. 按钮 `h-8/h-9/h-7` 与 `text-box` 作用域收敛** | `desktop/styles-shell.ts:221` + `desktop/ui/styles-craft.ts:16` | 移除 `.sg-suggestion-chip`、`.session-title-edit`、子 Tab 与小操作按钮上的 `text-box: trim-both`，补充 `min-height: 28/32/36px` 与 `white-space: nowrap` | 一次性修复全仓 **103** 个压扁按钮 + `71` 「添加记忆」等 **9** 个折行按钮 · **0.5 天** |
| **4. 全仓 `border-t` Footer 1:1 对称规则与套娃清理** | `styles-overhaul.ts:552` + `styles-shell.ts` + `styles-v2-foundation.ts` | 将 `.market-card-actions` 补 `flex-wrap: wrap` 并对齐上下对称边距；替换 `11` 处状态 `opacity` 为实色令牌；拆除 `appearance-preview-stage` / `inbox-decision-pane` 实线套娃边框 | 修复 `A17` 按钮溢出 + 改善 `1,189` 处底栏对称 + 清零工艺红线 · **1.0 天** |
| **5. 400px 抽屉与弹窗 Scrim 统一** | `desktop/styles-overhaul.ts` + `styles-plugin-drawer.ts` + `styles-v2-shell.ts` | 为 `400px` 右侧抽屉补统一轻遮罩并保持 `<main>` 宽度自适应，同时将 `32/32b`、`A18b` 转回受控居中模态框 | 一次解决 **15** 张抽屉屏 `75%–99%` 背景差与 `A20c` 搜索框裁切 + `32/32b/A18b` 形态偏差 · **1.5 天** |

## 3. 若吸纳 `Only_in_PRD1`（9 屏）所需新增页面、状态机与 DTO 清单

| PRD1 独有 Screen ID | 拟新增/扩展的前端模块落点 | 新增状态机 / 交互流 | 后端 / `evo-contracts.ts` DTO 增量 | 预估工作量 |
| :--- | :--- | :--- | :--- | :--- |
| **`A13b` 用量明细与退款记录** | `settings/usage-billing-details-pane.tsx`（由 `A13` 二级钻取进入） | 明细流水筛选（扣费 / 退款 / 冻结）、逐笔关联任务跳链、`导出明细 CSV` | 需后端分页账单流水 DTO (`UsageLedgerEntryDTO`: `entryId`, `kind: charge \| refund \| hold`, `creditsDelta`, `matterRef`, `refundReason`) | **2 天**（含后端/Mock 对接） |
| **`DS3-A05d` 报价过期与重报价** | `extensions/store-run-lifecycle-cards.tsx` 扩展过期分支 | 30 分钟报价倒计时失效态、`报价已过期` 标签、保留原参数与选择账户一键重新生成报价 | `StoreQuoteRead` 增加 `expiresAt` 与 `expired` 状态枚举 | **0.5 天** |
| **`DS3-A05e` 充值到账后继续运行** | `extensions/store-run-lifecycle-cards.tsx` + `topup-confirm-modal.tsx` | 官网充值回调唤醒/轮询刷新可用余额 -> 从「余额不足阻塞态」自动转为「可继续运行」按钮 | 现有 `billingAccounts` 轮询/回调事件复用 | **0.5 天** |
| **`DS3-A07f` 运行失败与一键重试** | `extensions/store-run-lifecycle-cards.tsx` 扩展 `failed` 态 | 明确展示「失败未扣费 / 已解冻预留 X credits」+ 原参数一键重试 | 现有 `StoreRunRead` 状态延伸 | **0.5 天** |
| **`DS3-A08f` 部分交付与按合格计费** | `session/session-sentiment-workflow-card.tsx` / `store-run-lifecycle-cards.tsx` | `2/5` 部分成功进度胶囊 + 扣费拆账（仅按合格份数计费、退回差额说明） | 需 `PartialDeliverySettlementDTO` (`submittedCount`, `deliveredCount`, `chargedCredits`, `refundedCredits`) | **1 天** |
| **`DS3-A10c` 申诉判定结果（成立/不成立）** | `session/session-appeal-status-card.tsx` | 双分支终态卡（成立：已全额退还 X credits；不成立：附核验依据说明） | `AppealReadDTO` 增加 `verdict: upheld \| rejected` 与 `verdictDetail` | **0.5 天** |
| **`DS2-A10d` 申诉补充材料弹窗** | `session/appeal-supplement-modal.tsx` | 申诉中状态（`A10b`）二次打开弹窗追加截图/文本说明并附在原申诉编号下 | 申诉补充提交接口 `appendAppealEvidence(appealId, files, note)` | **0.5 天** |
| **`S2-24` & `DS2-Cards`** | `web-harness/harness-m61-surfaces.tsx` + `ui/styles-wave-h2.ts` | 纯开发与视觉回归参考标本板（按钮锁态/骨架屏 + 会话卡片 8 态矩阵），不增加生产路由，仅同步纳入回归矩阵 | 无需后端 DTO | **0.5 天** |

## 4. 总结：建议的合入顺序（3 个 Sprint Wave）

1. **Step 1 · 先清红线与真值（1.5 天）**：清零扩展区 `dsh-plugin`/`nexscope`/`mcp:*`/`社区市场`/`Skills装配`/`requestId`/`Credits` 等卖家禁止术语；修 `A17` 底栏换行溢出；接入 `evo-contracts.ts` 未消费守卫；修复 Electron `app13-settings-billing` 初始路由与 `StoreWorkflowSection` 加载态死锁；补全 `A08e`/`A08f` 真实交付卡片。
2. **Step 2 · 全局壳层与工艺收口（3.0 天）**：`PageHeader` 内联 Zone 0（同步消灭 `70` 按钮遮挡与 `03` 欢迎页被顶出）；`AccountEntry` 语义与头像/用量统一；按钮 `h-8/h-9/h-7` 收敛及 `103` 扁钮/`9` 折行按钮修复；抽屉 scrim 与 `32/32b/A18b` 模态回归；替换 11 处 `opacity` 为实色令牌与拆除 `68`/`48` 套娃边框。
3. **Step 3 · 双版增量对齐与文档闭环（3.5 天）**：按 P0/P1 DTO 增补 PRD1 独有 `A13b` 账单流水+退款、报价过期/充值续跑/部分交付/申诉判定（`DS3-*`/`DS2-A10d`）；同步修订 Stitch PRD1/PRD2 工程文档至统一的 **155–160 屏全量口径**，最终达成「单一设计真源 ↔ 代码 1:1 像素与契约闭环」。
