---
name: fanqie-novel-autopilot
description: >-
  All-in-one Chinese web novel autopilot workflow (一条龙) covering hit-book style
  fingerprinting & prose polishing (爆款文风指纹、去AI味压至0、标点排版人味化、7维审稿、防写飘),
  Fanqie/Qimao signing strategy (连载模式2万字过签、过收录审、黄金前三章、反模板疲劳、拒签诊断),
  clean DOCX/cover packaging, and full Fanqie Writer browser automation
  (fanqienovel.com 建卷、断更解锁、历史改稿、免弹窗JSON上传、定时发布与单日上限兜底).
  Use whenever the user asks to plan, write, polish prose, extract style
  fingerprints, de-AI, pass Fanqie signing, overhaul an existing novel, export
  clean DOCX, or auto-publish/schedule chapters on Fanqie Novel.
---

# 番茄小说全流程一条龙工作流（文笔优化 × 过签约 × 全自动发布）

本 Skill 整合了**爆款文风指纹抽取、0-AI 味文笔精修、番茄过签约策略、纯净排版导出与番茄作家后台全自动发布**五大环节，支持**新书立项冲签约、已签约老书全面翻新、以及长篇日更全自动连载**一条龙交付。

## 核心参考手册（按需读取）

1. **【文笔优化】爆款文风指纹、去 AI 味、审稿与防写飘**：[prose-and-style-guide.md](./references/prose-and-style-guide.md)
2. **【过签约】立项避坑、黄金前三章、7 项终检与拒签诊断**：[fanqie-signing-guide.md](./references/fanqie-signing-guide.md)
3. **【自动化】番茄作家后台实操、限额兜底与验收手册**：[fanqie-browser-runbook.md](./references/fanqie-browser-runbook.md)

## 内置可执行工具（全自包含，任意目录直接可跑）

- 爆款文风指纹抽取与偏离检查：[style-fingerprint.mjs](./scripts/style-fingerprint.mjs)
- 去 AI 味硬核检测器（含全量 `data/rules.json`）：[deai-check.mjs](./scripts/deai-check.mjs)
- 防写飘禁词 + `AI=0` 拦截 + 零弹窗 JSON 打包器：[stage_fanqie_batch.py](./scripts/stage_fanqie_batch.py)
- 洁净中文排版 `.docx` 导出器（投稿/备份通用）：[export_clean_docx.py](./scripts/export_clean_docx.py)

---

## 一条龙五阶段标准执行流程

### 阶段一：赛道定调、后台体检与爆款文风指纹
1. **新书立项 / 征文**：
   - 先读 [fanqie-signing-guide.md](./references/fanqie-signing-guide.md)：无特殊征文要求时**默认选「连载模式」2 万字速测过签**（慎用 30 万字半连载模式）；确保书名 ≤ 15 字过收录审、标签精准对齐读者池、简介 300–450 字强钩子。
   - 若要贴合平台爆款文风，先抽取 2–3 篇同赛道头部样章的量化文风指纹并保存至 `设定/文风指纹.json`：
     ```bash
     node ~/.gemini/config/skills/fanqie-novel-autopilot/scripts/style-fingerprint.mjs \
       "<爆款样本>" --save "<项目目录>/设定/文风指纹.json"
     ```
2. **已签约老书翻新**：
   - 先派 `browser` 子代理只读体检番茄后台：`作品信息`、`数据中心`掉点、读者差评、`章节管理` 完整 `item_id` 映射表与 `草稿箱`；确认是否存在断更编辑锁与历史重号 Bug。

### 阶段二：锁死“四锁防写飘总纲”与分卷细纲
在项目目录 `<项目目录>/设定/` 下建立总纲并复制 [deai_config.json](./resources/deai_config.json) 为 `设定/去AI味.json`：
- **锁书名/简介卖点**、**锁唯一世界观与零容忍禁词表**、**锁常驻人物与反派阶梯**、**锁每 6–10 章一换景反模板疲劳节奏**（详见 [prose-and-style-guide.md](./references/prose-and-style-guide.md)）。
- 重点打磨**黄金前三章**（前 300 字入冲突、1,000 字内亮金手指、第 3 章跑通首个小高潮并抛大悬念）与**前 2 万字过签核心区**。

### 阶段三：分批写作、7 维审稿与强制 `AI = 0` 精修
1. 按 **8–16 章/批** 推进（单章 2,200–3,000 字、副标题 ≤ 24 字、对话占比 25%–45%、单句叙述段 < 50%、零破折号堆砌、零 AI 套话、零 Markdown 残留）。
2. 首章、高潮章、冲签前核心章按 [prose-and-style-guide.md](./references/prose-and-style-guide.md) 的 **7 维编辑打分表** 自检（日常章 ≥ 7.0，首章/高潮章 ≥ 8.0），并可用 `style-fingerprint.mjs --baseline` 检查文风偏移。
3. **强制门禁**：每一章必须通过 [stage_fanqie_batch.py](./scripts/stage_fanqie_batch.py)（内部调用 `deai-check.mjs`）：
   ```bash
   python3 ~/.gemini/config/skills/fanqie-novel-autopilot/scripts/stage_fanqie_batch.py \
     --book-id <BOOK_ID> \
     --chapters-dir "<项目目录>/精修稿" \
     --range <START>..<END> \
     --mode <publish|edit> \
     --volume "<分卷名，可选>" \
     --slot-map "<老书改稿映射JSON，可选>" \
     --forbidden "<逗号分隔零容忍禁词>" \
     --out "<ArtifactDir>/browser_sandbox/references/<batch>.json"
   ```
   凡任一章节 `AI 腔指数 > 0` 或命中禁词/格式错误，脚本直接拦截；逐处修改至 **100% 为 `AI 腔指数 0（自然）`** 后才允许放行。

### 阶段四：封面 / 纯净 DOCX 交付（按需）
- **投稿/邮件/离线备份需 `.docx` 时**：使用 [export_clean_docx.py](./scripts/export_clean_docx.py) 自动生成 `黑体 H1 标题 + 宋体首行缩进正文 + 规范全角中文弯引号` 的洁净文档。
- **需要设计/更换封面时**：生成 3:4 竖版无乱码封面，暂存至 `<ArtifactDir>/browser_sandbox/uploads/` 后在 `作品信息` 替换。

### 阶段五：番茄作家后台全自动发布、限额兜底与线上终检
严格按 [fanqie-browser-runbook.md](./references/fanqie-browser-runbook.md) 驱动已登录的 `browser` 子代理（始终复用同一子代理，不 `kill`）：
1. **零上传弹窗**：直接读取 `<ArtifactDir>/browser_sandbox/references/<batch>.json` 在编辑器写入，绝不用 `.docx` 批量上传触发确认弹窗。
2. **断更解锁 / 建卷 / 改重号**：断更老书先发 1 篇精修新章解锁编辑权限；新大卷通过 `编辑分卷 → + 新建分卷 → i.tomato-confirm → 确定` 建卷；重号章节同时改写章节号与副标题顺延修正。
3. **固定发布参数**：错别字弹窗点 **`提交`** → 选 **`仅基础检测`**（跳过限次风险检测）→ `发布设置` 核对分卷与标题、勾选 **`是否使用AI = 否`** → 提交并校验 `publish_article` 返回 `HTTP 200 code: 0`。
4. **单日 10 万字上限（`code: -1019`）合规兜底**：
   - 发新章遇 `-1019`：**优先切换官方次日 `定时发布`**（如 `00:05` 起每 5 分钟一章或按日更 12:00/18:00 排期），若不可用则自动 **`存草稿`** 零丢稿；
   - 批量覆盖修改旧章遇 `-1019`：安全暂停并生成续传 JSON，经用户同意后用 `schedule` 定次日 `00:05` 自动续传。
5. **终检与简洁汇报**：逐页核验 `章节管理`（编号连续无重号、`0` 错别字、实时预览防缓存）、`草稿箱` 与 `作品管理` 总字数/推荐状态；按里程碑向用户简洁汇报结果（除非用户要求，否则不刷屏罗列单个章节 `.md`/`.txt` 链接，也不额外录屏）。
