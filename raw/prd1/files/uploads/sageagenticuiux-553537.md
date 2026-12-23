# Sage.app 全景 Agentic UI/UX 交互闭环 SOP 规范手册

> **文档标识**：`SOP-SAGE-UIUX-20261210`  
> **适用版本**：`Sage 0.2.6+ (Apple Silicon arm64 / Developer ID 双公证正式发行版)`  
> **唯一设计基准**：Figma `dnmr3E1NLP19pX3X3ZSRxo` (`node-id=0-1`，20 个产品分区 / 104 个产品设计帧)  
> **架构契约依据**：`ADR-0491`、`ADR-0542`、`ADR-0543`、`ADR-0589`、`ADR-0631`、`ADR-0633`、`ADR-0642`、`ADR-0645`、`ADR-0649`  
> **设计标尺规范**：`DESIGN.md` v2.7（7 级排版字阶、4 级解剖圆角、3 级物理海拔、5 组三合一风格资产）

---

## 目录（Table of Contents）

1. [总则与系统级设计宪章（Core Tenets & IA Architecture）](#1-总则与系统级设计宪章core-tenets--ia-architecture)
2. [设计系统与物理标尺规格（Design Tokens & Geometry System）](#2-设计系统与物理标尺规格design-tokens--geometry-system)
3. [Zone 0 · 窗口壳层与全局导航系统（Shell & Navigation Framework）](#3-zone-0--窗口壳层与全局导航系统shell--navigation-framework)
4. [Zone 1 · 任务启动与首页开工闭环（Task Launch & Home Studio）](#4-zone-1--任务启动与首页开工闭环task-launch--home-studio)
5. [Zone 2 · 对话执行台与多专家协同流（Session Canvas & Multi-Agent Execution）](#5-zone-2--对话执行台与多专家协同流session-canvas--multi-agent-execution)
6. [Zone 3 · 事项清单与全生命周期工作流（Matter Lifecycle & Workflow Queue）](#6-zone-3--事项清单与全生命周期工作流matter-lifecycle--workflow-queue)
7. [Zone 4 · 资源目录与扩展生态体系（Resource Catalog & Ecosystem）](#7-zone-4--资源目录与扩展生态体系resource-catalog--ecosystem)
8. [Zone 5 · 本地工作区与知识体系（Workspace & Knowledge Core）](#8-zone-5--本地工作区与知识体系workspace--knowledge-core)
9. [Zone 6 · 账号、安全与用量账单系统（Account, Security & Billing Governance）](#9-zone-6--账号安全与用量账单系统account-security--billing-governance)
10. [端到端交互状态机与异常防御规程（State Machine & Defensive UX）](#10-端到端交互状态机与异常防御规程state-machine--defensive-ux)

---

## 1. 总则与系统级设计宪章（Core Tenets & IA Architecture）

Sage.app 是一款面向跨境电商决策者与专业操盘手的 **任务导向型 AI 专家协同桌面工作台（Task-Oriented Multi-Agent Studio）**。其核心交互模式区别于传统的 Chat 聊天框套壳，将“对话”下沉为执行底座，将“事项交付（Business Matter）”与“产物沉淀（Deliverables）”上升为主交互界面。

```mermaid
flowchart TD
    Shell["Zone 0: 桌面系统薄壳 (Electron 43.3.0 + macOS hiddenInset)"]
    Nav["常驻侧栏导航 (工作 3 态 + 资源 4 域 + 本地工作区)"]
    
    subgraph CoreLoop ["核心业务循环 (The Core Agentic Loop)"]
        Z1["Zone 1: 首页启动静息态<br/>(自然语言输入 / 专家引荐 / 结构化立项确认)"]
        Z2["Zone 2: 对话执行态<br/>(流式多路推理 / 计划卡 / 审批中断 / 侧聊分叉)"]
        Z3["Zone 3: 事项生命周期<br/>(收件待办 / 进行中监控 / 成果验收 / 项目工单)"]
    end
    
    subgraph Resources ["能力与环境底座 (Capabilities & Context)"]
        Z4["Zone 4: 资源大厅<br/>(53 岗位专家 / 插件市场 / 本地自动化)"]
        Z5["Zone 5: 真实数据根<br/>(工作区文件树 / 知识库 RAG / 代码版本)"]
        Z6["Zone 6: 治理与账单<br/>(安全根归属 / 本机费用预估 / 云端同步)"]
    end

    Shell --> Nav
    Nav --> CoreLoop
    CoreLoop <--> Resources
```

### 1.1 MECE 交互分区总则
根据 [ADR-0442](file:///Users/pray/project/Sage_hub/Sage/docs/adr/ADR-0442.md) 与 [ADR-0589](file:///Users/pray/project/Sage_hub/Sage/docs/adr/ADR-0589.md)，全应用严格划分为 7 大互斥、完全穷尽的交互分区（Zones 0–6），界面中任何控件或弹窗均有且仅有一个归属分区，杜绝跨功能同义词堆砌与入口冗余。

### 1.2 核心体验法则（The 5 Invariants）
1. **真实事实唯一源（Single Source of Truth）**：严禁在 UI 渲染层为了“展示完整”而伪造 mock 进度（例如：进度条没有子任务时显示 0% 或骨架屏，后端未就绪时诚实报出 `FeatureGateNotice` 与原因码，不得静默降级或吞没错误）。
2. **人机权责分明（Human-in-the-Loop & Gating）**：写操作、敏感工具调用（文件擦写、网络请求、配置变更）必须有结构化审批中断（Approval Gate）；执行过程可随时暂停、介入、反悔（Undo Writeback）。
3. **零敏感明文落盘（Zero Plaintext Secret Exposure）**：API Key、Logto 令牌、OAuth Refresh Token 严禁出现在渲染层 DOM、控制台输出、普通备份或日志文件中，统一由主进程 `safeStorage`（macOS 登录钥匙串）密封持久化。
4. **状态与视角恒常性（DOM Constancy & State Resilience）**：流式消息原地追加，换行与 Markdown 解析不跳动；窗口尺寸、侧栏展开态、未发送草稿在冷重启后 100% 原位恢复。
5. **极简物理质感（Hairline Atmospheric Aesthetic）**：基于浅色细线（`1px solid var(--sage-border)`）、严苛圆角层级与克制的物理阴影，构建低噪声、高信息密度的专业工作台质感。

---

## 2. 设计系统与物理标尺规格（Design Tokens & Geometry System）

### 2.1 色彩系统（Color Palette & Semantic Tokens）
系统预置 5 组三合一风格（Fashion Editorial、Classic Minimal 等），并支持暗色模式（Dark Mode）。所有色彩通过全局 CSS 变量分发：

| 语义 Token | 浅色基准（Light） | 深色基准（Dark） | 适用场景与对比度约束 |
| :--- | :--- | :--- | :--- |
| `--sage-canvas` | `#fbfaf7` | `#0e0d0c` | Level 0 画布底层背景色 |
| `--sage-sidebar` | `#f3f0ea` | `#161412` | 左侧导航栏与轻量边栏分栏背景 |
| `--sage-surface` | `#ffffff` | `#1a1815` | Level 1 内容卡片、输入框、面板底色 |
| `--sage-raised` | `#f4f0e8` | `#221f1b` | 悬停状态底色、次级强调区域 |
| `--sage-overlay` | `#ece8e0` | `#2b2722` | Level 2 弹窗浮层背景、模态框底色 |
| `--sage-ink` | `#111111` | `#f3f0ea` | 一级正文字色，对比度 $\ge 7:1$ (WCAG AAA) |
| `--sage-muted` | `#4f4a43` | `#bdb6aa` | 次级说明文案，对比度 $\ge 4.5:1$ (WCAG AA) |
| `--sage-faint` | `#6b665e` | `#8f887d` | 占位符、辅助弱文字，对比度 $\ge 3:1$ (WCAG 1.4.11) |
| `--sage-border` | `#dfd9ce` | `#2e2a25` | 标准边框、卡片边线（1px 实体分割） |
| `--sage-brand` | `#d5273c` | `#f25f71` | 品牌主红色，按钮悬停与关键行动项 |
| `--sage-unread` | `#c8102e` | `#f25f71` | 待处理徽标、紧急红点提示 |
| `--sage-success` | `#2e7d5b` | `#5bb98c` | 事项验收通过、成功指示 |
| `--sage-warning` | `#9a5b13` | `#e0a458` | 需要我决定（琥珀色）、待办告警 |

### 2.2 排版字阶系统（Typography Scale）
全应用禁止手写无拘束的绝对 `font-size: Npx`，严格锁死在 7 级语义字阶中（字体优先栈为 `"Manrope", "Noto Sans SC", -apple-system, sans-serif`，等宽代码栈为 `"Cousine", monospace`）：

| 级别 Token | 字号 / 行高 | 字重 | 语义用途与排版约束 |
| :--- | :--- | :--- | :--- |
| `display-lg` | `28px / 36px` | 600 SemiBold | 仅限首页问候标题（`.home-hero-title`）、首启登录页大标题 |
| `headline-page` | `20px / 28px` | 600 SemiBold | 全局一级页面大标题（`PageHeader H1`），禁止超过 20px |
| `headline-section`| `16px / 24px` | 600 SemiBold | 模块卡片标题、对话回合标题、抽屉头标题 |
| `body-md` | `14px / 24px` | 400 Regular | 消息转录正文、文档内容展示、长篇阅读流 |
| `body-sm` | `13px / 20px` | 500 Medium | 表单输入控件、标准按钮文字、列表主要行文字 |
| `caption-sm` | `12px / 18px` | 400 Regular | 状态胶囊、时间戳、副文本标签（启用等宽数字 `tnum 1`） |
| `badge-xs` | `11px / 16px` | 600 SemiBold | 未读计数微标、专家类型小标签、精简分面计数器 |
| `mono-code` | `12px / 19px` | 400 Regular | 代码片段、SHA 摘要、JSON 响应、参数表达式 |

### 2.3 四级结构圆角（Anatomical Radius Hierarchy）
遵照 Stitch 2.7 规范升级，彻底消除“对话框直角”违和感：
- **`6px` (Control Radius)**：基础交互控件——按钮（Buttons）、输入框（Inputs）、下拉选单（Select）、标签胶囊（Chips）、微标（Badges）。
- **`10px` (Block Radius)**：会话气泡（Message Bubbles）、代码围栏（Code Blocks）、分面菜单（Facets）、次级浮动组件。
- **`14px` (Card Radius)**：主内容卡片（Cards）、任务行（Task Rows）、模态对话框（Modals / Dialogs）、抽屉容器（Drawers）。
- **`999px` (Pill Radius)**：搜索胶囊、顶栏状态点、未读红点、快捷跳转药丸钮（Scroll Bottom Pill）。

### 2.4 三级物理海拔体系（Elevation Architecture）
- **Level 0（画布层）**：`background: var(--sage-canvas)`，零阴影，纯细线 Hairline 分区。
- **Level 1（静态内容容器）**：`background: var(--sage-surface)`，`border: 1px solid var(--sage-border)`，**严禁使用任何 `box-shadow`**（杜绝无意义浮空厚重感）。
- **Level 2（瞬态浮层与聚焦舱）**：`border: 1px solid var(--sage-border-tertiary)`，叠加 `box-shadow: var(--sage-shadow)`。仅允许应用在全局模态对话框、操作 Popover、输入激活时的 Composer 聚焦舱。

---

## 3. Zone 0 · 窗口壳层与全局导航系统（Shell & Navigation Framework）

### 3.1 桌面原生窗口外壳与标题栏规格
1. **macOS 沉浸式集成**：主窗口采用 `titleBarStyle: 'hiddenInset'`，窗口控制三色灯紧凑内嵌于页面左上角，保留拖拽区域（`-webkit-app-region: drag`），页面主体内容不得被交通灯遮挡。
2. **顶栏状态舱（`.shell-topline`）**：
   - 右侧常驻轻量状态点（`.shell-status`）：`已就绪 (绿色)`、`重连恢复中 (琥珀色)`、`服务不可用 (红色)`。点击直接呼出“设置 › 帮助与诊断”抽屉。
   - 通知中心铃铛：仅当未读通知 `>0` 时展示红色小圆标；点击呼出通知列表浮层。
   - 顶部系统横幅（`<ReadStatus>`）：冷启动 800ms 内不展示闪烁文本；连接正常时彻底返回 `null`（绝不重复占位）；发生网络断连或身份鉴权失败时，呈现高对比度横条与“重试”按钮。

### 3.2 侧边栏双分类信息架构（IA）与导航定序
侧边栏严格分为五大段落，全长与全序受 `figma-surface-alignment` 自动化门禁保护：

```
[新任务 (⌘N)]         <-- 顶部快速发起行动项
[搜索 (⌘K)]           <-- 快速检索全局对象
--------------------
[工作]                <-- 分类 1（日常运转流）
  • 进行中 [角标]      <-- 活跃会话与待跟进任务
  • 收件   [角标]      <-- 需要我决定的审批与外部输入
  • 成果              <-- 已验收的跨任务交付资产
--------------------
[资源]                <-- 分类 2（组织生产资料）
  • 专家              <-- 53 席内置/自建数字员工目录
  • 知识中心          <-- 本地文档分块、向量与 Wiki
  • 扩展              <-- MCP 工具连接器与专业技能
  • 自动化            <-- 定时调度与文件目录事件监听
--------------------
[工作区]              <-- 分隔线下方：本地工作区树
  • 全部任务          <-- 完整事项列表与批量归档
  • 工作区A (置顶)
  • 工作区B
--------------------
[底栏]
  • 用量与预估        <-- 本地花费预估与上下文监控
  • 账号与设置        <-- 个人资料、偏好与安全控制
```

### 3.3 响应式断点与折叠行为
- **标准宽视口（$\ge 1100px$）**：完整双列/三列展开，侧栏宽定为 `256px`。
- **紧凑视口（$860px \sim 1100px$）**：内容主列自适应压缩，右侧辅助轨（Artifact Rail）默认收敛为图标折叠态。
- **窄视口（$< 860px$）**：侧栏自动收缩为 `52px` 极简图标轨（隐藏文字分组标签）；用户按下 `⌘\` 快捷键可瞬态滑出覆盖式抽屉，点击背景遮罩平滑收回。

---

## 4. Zone 1 · 任务启动与首页开工闭环（Task Launch & Home Studio）

首页不是一个枯燥的聊天列表，而是用户任务启动的“静息态工作室（Resting Studio）”。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 (跨境决策者)
    participant Home as 首页启动舱 (Zone 1)
    participant Plan as 立项规划服务 (Kickoff Planner)
    participant Kernel as 任务内核 (Matter Custody)
    participant Session as 专家协同画布 (Zone 2)

    User->>Home: 1. 在集中输入框键入经营目标 (或挑选推荐任务卡)
    User->>Home: 2. (可选) 点击挂载工作区、指定责任专家或附加参考附件
    User->>Home: 3. 点击「发起任务」
    Home->>Plan: 4. 创建轻量规划会话 (Utility Session) 生成 AI 计划草案
    Plan-->>Home: 5. 快速渲染「开工确认卡 (Kickoff Card)」
    Note over Home: 展示目标摘要、交付物定义、主责专家与折叠的 7 段步骤
    User->>Home: 6. 检视/修改关键交付物定义，点击「开始执行」
    Home->>Kernel: 7. 正式铸造任务事项 (Business Matter: formal)
    Kernel->>Session: 8. 无缝转场至画布，开启多专家流式协同
```

### 4.1 静息态输入舱（Home Composer）交互规格
1. **视口聚焦**：内容最大宽度严格锁定在 `min(780px, calc(100% - 56px))`，提供专注的写作与立项体验。
2. **多模态挂载能力**：
   - **工作区绑定**：默认关联当前活跃工作区；支持一键切换或创建临时空工作区。
   - **专家指定**：支持键入 `@` 唤起 53 席专家快捷挑选，卡片自动展示专家头像与职责标签。
   - **附件拖拽准入**：支持将本地 PDF/DOCX/XLSX/MD 直接拖入输入框，底层触发 `main-owned` 安全来源准入校验（防止跨数据根逃逸）。
   - **预选知识库防竞态**：用户在输入框底部选中知识库 Chip 时，系统通过原子上下文同步，彻底杜绝首条消息发送时的关联竞态。
3. **“试试这些”智能引荐卡片**：在视口 $\ge 680px$ 下，以 `2 × 2` 紧凑网格展示 4 项高频跨境场景建议（如“选品竞品分析”、“Listing 诊断重写”、“差评 VOC 聚类”）；点击直接将专业 Prompt 预填入输入框，不破坏用户既有输入。

### 4.2 待关注事项聚合卡（Attention Card）
- 当本地有待办或正在跑的任务时，首页输入框下方展示单张高密度分节卡片。
- **优先级排序**：需要人工决策的待办项（`待我处理`，琥珀色指示点）永远置顶；其次为正在执行的后台事项（`进行中`，运转动画点）。
- **信息展示**：单行展示事项标题、所属工作区、触发原因与相对时间（例如“10 分钟前”）；点击事项直接深链接跳转至对应的画布与决策卡，零上下文丢失。

### 4.3 结构化开工确认卡（`.sg-kickoff-card`）规格
用户发送目标后，系统首屏生成结构化立项确认卡：
- **核心视口信息**：仅平铺 `目标摘要`（只读）、`交付物形态`（可编辑输入框）、`主责专家`（可更换下拉选单）、`关联工作区`。
- **AI 规划草案折叠区**：7 段详细步骤（目标拆解、依赖、风险预判等）置于 `<details class="sg-kickoff-plan-fold">` 中，默认收起；用户按需展开核对，绝不遮挡下方的“开始执行”主行动按钮。
- **单一行动项**：底部高亮主按钮为 `开始执行`，次按钮为 `取消`。点击开始执行后，草稿原子转为活动事项。

---

## 5. Zone 2 · 对话执行台与多专家协同流（Session Canvas & Multi-Agent Execution）

### 5.1 消息流与转录保真体系（Transcript Fidelity）
1. **Markdown 原地恒常性渲染**：流式生成期间采用增量虚拟节点渲染；模型完成输出后，原地由 `rehype-highlight` 做代码语法高亮，文字与代码块位置零抖动。
2. **深度思考块（Reasoning / Thinking Block）**：对于具备 CoT 思维链的模型输出，思考过程收拢在带圆角的弱色卡片中，默认折叠并展示“已深度思考 (耗时 N 秒)”；点击展开查看思维轨迹，不干扰主回答阅读。
3. **已核验引用分级（Trust CiteStrip）**：
   - 引用来源属于本地真实知识库分块时，展示绿色盾牌图标及精准文档名面包屑，点击抽屉右侧滑出原始文档分块对比。
   - 属于模型自带外部网络外链时，展示浅灰外跳图标，点击调用主进程 `shell.openExternal` 并在浏览器中安全打开，杜绝伪造本地权威。

### 5.2 审批流与安全中断卡片（Approval Gate UX）
当专家执行高危工具时（如在工作区修改文件、发起网络调用、执行构建），协同流程自动挂起进入中断等待态：

| 中断类别 | 视觉呈现与交互形式 | 用户操作与系统行为 |
| :--- | :--- | :--- |
| **工作区文件写回 (File Writeback)** | 红色警告卡片，内联展示 Monaco 双栏 Diff 比较（原文件 vs 提议修改） | **[批准写回]**：原子写入并保留历史回滚快照；<br/>**[拒绝并反馈]**：流程恢复，专家收到拒写反馈并调整方案。 |
| **高危命令执行 (Shell Execution)** | 黑色终端样卡片，精确列出完整命令行与预期执行目录（受 Seatbelt 沙箱保护） | **[允许执行一次]**：执行并回显输出流；<br/>**[永久拒绝]**：终止该分支。 |
| **澄清追问 (Clarification)** | 专家提问气泡下方展示结构化表单（支持单选或文本追加） | 用户提交后，输入直接注入到该专家的上下文槽位继续执行。 |

### 5.3 侧聊分叉与集成终端轨（ArtifactRail Integration）
右侧辅助栏（Artifact Rail）集成会话的三大扩展维度：
- **成果档案（Artifacts Tab）**：按时间轴归集本会话中产生的所有交付文档、导出的 XLSX、生成的代码文件，支持一键在 Finder 中定位。
- **侧聊抽屉（Side-Chats Tab）**：当主任务正在进行时，用户可以针对某一步骤拉出“专家侧聊”，不污染主事项的上下文与决策日志。
- **集成终端（Terminal Tab）**：展示后台任务的实时日志与 PTY 交互通道。

---

## 6. Zone 3 · 事项清单与全生命周期工作流（Matter Lifecycle & Workflow Queue）

事项（Business Matter）是 Sage 区别于普通聊天工具的核心对象。

```mermaid
stateDiagram-v2
    [*] --> Draft: 新建输入
    Draft --> KickoffReady: 结构化规划完成
    KickoffReady --> InProgress: 点击「开始执行」
    Draft --> [*]: 取消
    
    state InProgress {
        [*] --> Executing: 专家流水线运行中
        Executing --> WaitingDecision: 触发审批中断
        WaitingDecision --> Executing: 人工批准通过
        Executing --> NeedReview: 产出初稿 / 自检完成
    }
    
    InProgress --> Accepted: 人工验收成果通过
    InProgress --> Terminated: 中途人工终止 / 归档
    
    Accepted --> Archived: 移入历史归档库
    Terminated --> Archived: 标记为放弃/重复
    Archived --> [*]
```

### 6.1 `收件（Inbox）` · 待办优先与渠道接入抽屉
1. **决策优先（Need Decision First）**：打开收件页，首屏顶部直出 `需要我决定` 队列，按紧急度展示所有挂起的审批卡与任务提问，用户无需下翻即可逐项“通过”或“驳回”。
2. **外部渠道接入侧滑抽屉**：
   - 页面右上角保留“渠道配置（飞书 / 企微 Webhook）”次按钮。
   - 点击从右侧滑出抽屉，配置飞书自建应用 `App ID` / `App Secret` 与长连接开关，未配置时主界面保持清爽，绝不堆砌大块空配置卡片。

### 6.2 `进行中（In Progress）` · 矩阵监控台
- 提供 **列表视图（List View）** 与 **看板视图（Board View）** 双向平滑切换。
- 列表项采用标准化的 `TaskRow` 组件：左侧清晰展示事项标题与工作区标签，中间为当前活跃的专家头像栈，右侧为最新状态动效点与相对更新时间。
- 批量操作栏：选中多项时，底部浮现批量操作条，支持“批量暂停”、“批量移入归档”。

### 6.3 `成果（Deliverables）` · 验收与资产库双重视角
- **Tab 1 · 待验收事项（Pending Acceptance）**：集中呈现所有模型宣称“已完成”但尚未经人类确认的事项；点击直接进入“成果检视模式”。
- **Tab 2 · 产物资产库（Asset Library）**：跨事项沉淀的 5 类标准成果（市场分析报告、Listing 文案包、代码补丁包、投流创意表、数据诊断看板），提供按类型检索与批量下载。

---

## 7. Zone 4 · 资源目录与扩展生态体系（Resource Catalog & Ecosystem）

### 7.1 53 席数字员工目录（Experts Directory）规格
1. **无感响应式网格**：目录自适应渲染为 1–6 列平铺网格，常规最小列宽 `196px`，卡片内边距 `12px`，四周预留 `4px` 焦点环热区。
2. **统一资产与微表情**：
   - 目录网格使用精细裁剪的 `48px` 角色圆形头像。
   - 专家个人资料页（Detail View）顶部使用高清 `128px` 专属头像，背景采用与专家专属色调配比的柔和光晕。
3. **专家能力面板**：清晰罗列该专家的“核心专长（Prompt Mandate）”、“配备的专业工具”、“挂载的专属知识库”，以及“历史参与事项”。
4. **自建专家 7 步向导（Expert Creation Wizard）**：
   - 支持从“空白创建”或从“已有官方专家复制模板”。
   - 7 步包括：基本身份设定、职责定义、语气风格微调、知识库挂载、MCP 工具授权、测试对话验证、正式发布。
   - 保存草稿支持本地自动断点恢复，中途退出不丢失已配置项。

### 7.2 扩展管理（Extensions & MCP Tooling）
1. **两级分面管理**：
   - **已安装插件（Installed Plugins）**：展示本地加载的 MCP 服务器（如 Filesystem、Brave Search、GitHub、Slack）。每个连接器卡片展示在线心跳、已暴露工具数量、最近调用错误。
   - **精选市场（Featured Market）**：提供跨境精选技能与经过安全审计的 MCP 扩展，提供一键安装与依赖检查。
2. **连接器权限隔离**：每个 MCP 工具细分为“只读查询”、“需人工审批写操作”、“完全信任自动执行”三级授权档位。

### 7.3 本地自动化（Automations & Triggers）
1. **双触发源统一体系**：
   - **定时触发（Cron Schedules）**：支持固定时间点（如每周一早 9:00 生成周报）、间隔轮询；支持配置失火补偿策略（Misfire Policy）。
   - **文件监听触发（Directory Watchers）**：监听本地指定文件夹（如采购单落盘目录），新增文件时自动提取结构化参数并激活指定专家流水线。
2. **执行历史回溯**：提供完整的自动化运行日志树，精确记录每次唤醒的时间戳、触发参数、生成的工单号及执行成功率。

---

## 8. Zone 5 · 本地工作区与知识体系（Workspace & Knowledge Core）

### 8.1 本地工作区（Workspace Core）
1. **本地绝对目录绑定**：每个工作区对应用户文件系统中的一个真实合法绝对路径，主进程严格校验真实物理目录，拒绝相对路径与符号链接越界。
2. **工作区规则继承（Workspace Rules）**：
   - 工作区内支持配置专有的自然语言规则（如“代码必须遵循 Google TypeScript 规范”、“文案一律采用北美本土化口语风格”）。
   - 规则支持版本化历史追踪（Versioning），每次修改留下带时间戳的审计版本，支持一键回滚历史版本。
   - 该工作区下的所有专家会话在启动时，规则会自动作为底层宪章注入上下文。
3. **工作区双视图交互**：
   - **概览模式（Dashboard View）**：展示工作区关联的事项进展、统计图表、最近涉及的成员专家。
   - **文件下钻模式（Files Explorer）**：提供两栏式目录树下钻浏览，支持只读代码高亮预览、附件拖放导入与撤销写回堆栈管理。

### 8.2 知识中心（Knowledge Core & Hybrid RAG）
1. **多格式文档解析流**：
   - 纯 JS 驱动解析 PDF（提取文本与分页）、DOCX（转语义 Markdown 保持标题层级）、XLSX（按工作表转为 Markdown 表格）、Markdown/TXT。
   - 采用结构感知分块技术（Structure-Aware Chunking），自动在切片头部附加 `#`–`######` 标题面包屑路径，围栏代码块与表格永不断裂。
2. **Schema v4 混合检索（Hybrid Search RAG）**：
   - 采用 SQLite FTS5 关键词检索 + 向量余弦相似度（OpenAI-Compatible `/v1/embeddings`）双通道计算。
   - 通过 RRF 算法（Reciprocal Rank Fusion, $k=60$）融合排序，离线或无向量服务时平滑降级为纯 BM25 检索。
3. **Repo Wiki 增量沉淀**：支持为工作区生成代码与业务架构知识索引（Repo Wiki），自动捕捉核心概念并建立关联图谱。

---

## 9. Zone 6 · 账号、安全与用量账单系统（Account, Security & Billing Governance）

### 9.1 数据根归属与安全启动门控（ADR-0543 / ADR-0645）
Sage 0.2.6 具备严格的设备数据所有权保护机制（Data Root Ownership Gate）：

```
[启动 Sage.app]
       │
       ▼
[持锁检测数据根状态] ───(全新空目录)───► [自动密封写入 root-owner.json (0600)] ───► [正常启动进入工作台]
       │
       ├─(已有有效封印)───► [safeStorage 解封主体往返校验] ───(校验成功)───► [正常启动进入工作台]
       │                                                      │
       │                                                 (密钥不匹配)
       │                                                      ▼
       │                                             [硬拒绝: root-owner-invalid]
       │
       └─(非空且未绑定旧根)
              │
              ▼
   [呼出原生归属维护确认框 (三选一)]
              │
              ├─► 【确认归属并绑定】 ──► 写入 0600 元数据备份回执 ──► 密封 owner ──► 正常进入
              ├─► 【选择新空目录】   ──► 选择新空目录 ──► 释放原根锁 ──► 重启到新目录
              └─► 【取消并退出】     ──► 释放锁 ──► 原数据零字节改动退出 (Exit 2)
```

1. **全新安装**：在首次启动时，主进程自动通过系统钥匙串将本地随机生成的设备标识密封落盘为 `root-owner.json`（模式 `0600`），随后进入内置 Profile 模板安装。
2. **升级保护与旧根迁移**：
   - 若检测到目录非空且无归属记录，主进程在触碰任何业务文件和启动 Host 之前，主动弹出 **三选一原生维护确认框**。
   - 绝不在无人值守状态下静默认领旧数据，充分保障跨用户、跨主体的资产隔离。
3. **钥匙串解封强校验**：每次启动必须经由 `safeStorage.decryptString` 反解主体；若数据根被非法拷贝至其他机器（钥匙串丢失或密钥错配），系统立即硬拒绝并退出，原样保护磁盘字节不被破坏。

### 9.2 个人资料与云端账号连接（BC-19 闭环）
在设置中的“个人资料”页面内提供云端账号（Staging / 生产环境）连接管理：
- **云账号只读展示**：通过 Native PKCE 授权换取 `desktop.commerce.read` 令牌后，主进程自动从 `GET /api/desktop/account` 读取绑定的用户昵称及邮箱。
- **未建档引导提示**：若用户未在官方网站完成首次登录，卡片精准呈现提示信息（“请先在浏览器完成一次网站登录，再返回 Sage 重试。请使用同一个账号。”）并提供 `[打开网站]` 快捷按钮，引导用户前往网页完成建档。
- **即时刷新**：提供 `[重新读取]` 按钮，支持用户在浏览器完成建档后一键刷新本地会话。

### 9.3 本地花费预估与额度监控（Billing & Observability）
1. **确定性本地花费预估（Billing Estimate）**：
   - 系统依照实际发生的本地执行事件（工作流运行、审查报告产出、代码重构、Playbook 步骤），结合用户可配置的参考单价表，在本地计算预估金额（CNY）。
   - 界面明确标注文档：“本地参考估算 · 实际扣费以云端账户为准”，诚信透明。
2. **额度告警与上下文用量阈值（Usage Thresholds）**：
   - 监控模型上下文 Window 占用（Tokens 百分比）；支持用户自定义预警水位线（如 75%、90%）。
   - 水位线触达时，在会话标题栏与用量面板展示琥珀色轻量告警，提示用户及时归档或压缩上下文。

---

## 10. 端到端交互状态机与异常防御规程（State Machine & Defensive UX）

### 10.1 全局四大 UI 状态处理规程（The 4 UI States）
所有静态页面、卡片与数据表格必须严格实现以下四态闭环，杜绝任何空白死态：
1. **加载中（Loading）**：超过 200ms 未返回时展示轻微骨架动效（Skeleton Pulse）或微旋标；禁止长久阻塞交互。
2. **就绪与内容呈现（Content Ready）**：以标准字阶与海拔规范完整呈现，支持双主题对比度。
3. **诚实空状态（Empty State）**：空列表展示优雅的说明图标、一句话原因说明（如“当前工作区暂无已完成的成果”），以及明确的正向行动按钮（如“+ 发起新任务”）。
4. **失败与拒绝态（Error / Refusal State）**：
   - 严禁向用户抛出原生未格式化异常堆栈或机械错误码（如 `500 INTERNAL SERVER ERROR` 或裸 `desktop-token-expired`）。
   - 统一通过 `explainRefusal(what, code)` 转换为人话说明与可操作的解法（例如：“登录会话已过期，请在个人资料页点击重新登录”）。
   - 机械错误码统一收敛入元素的 `data-reason="..."` HTML 属性中，便于技术排查与自动化探针断言。

### 10.2 键盘快捷键体系（Keyboard First Ergonomics）
系统提供高度契合 macOS 人机工程学的全局快捷键系统：

| 快捷键（macOS） | 触发行为与交互目标 |
| :--- | :--- |
| `⌘ + N` | 在任何页面瞬间切换到首页启动静息态，光标自动聚焦于主输入框 |
| `⌘ + K` | 唤出全局联邦搜索浮层（支持跨文档、专家、工单与历史会话查找） |
| `⌘ + \` | 快速展开或折叠左侧导航栏（在窄屏下调出瞬态边栏抽屉） |
| `⌘ + ,` | 直接打开系统设置中心全屏面板 |
| `Esc` | 关闭当前处于顶层的模态对话框、操作浮层或退出搜索回到来源页 |
| `Enter` / `⌘ + Enter` | 提交表单 / 在会话输入框中发送消息（支持换行与发送逻辑分离配置） |

---

## 结语（Summary）

本 SOP 规范手册确立了 **Sage.app 0.2.6+** 完整、MECE、无死角的系统交互闭环。所有后续开发与迭代必须严格以此规范为审验标准，确保产品无论在代码架构、界面美学、人机协作还是安全合规上，均达到最高级别的工业级品质要求。
