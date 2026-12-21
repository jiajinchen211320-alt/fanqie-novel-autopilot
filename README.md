# 🍅 从「签约申请未通过」到稳定日更拿稿费：AI 写网文去 AI 味（压至 0）× 番茄过签约 × 作家后台全自动发布一条龙 Agent Skill

> **别再用 AI 裸写 30 万字模板文等拒签了！**  
> 这是一套在真实番茄小说连载与老书翻新实战中踩完所有坑后沉淀下来的 **开箱即用 Agent Skill（零外部依赖，兼容 Antigravity / Claude Code / Cursor / Codex）** —— 覆盖 **爆款文风指纹抽取 → AI 腔指数硬卡 0 → 防写飘四锁总纲 → 番茄过签约 7 项终检 → 作家后台免弹窗全自动建卷/改稿/定时发布** 完整一条龙！

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-orange.svg" />
  <img alt="AI Flavor Gate" src="https://img.shields.io/badge/AI%20%E8%85%94%E6%8C%87%E6%95%B0-%E5%BC%BA%E5%88%B6%200%EF%BC%88%E8%87%AA%E7%84%B6%EF%BC%89-brightgreen" />
  <img alt="Zero Dependencies" src="https://img.shields.io/badge/Python%20%2F%20Node-%E9%9B%B6%E7%AC%AC%E4%B8%89%E6%96%B9%E4%BE%9D%E8%B5%96-blue" />
  <img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-Antigravity%20%7C%20Claude%20Code%20%7C%20Cursor-purple" />
</p>

---

## 🔥 为什么需要这套 Skill？（血泪踩坑前后真实对比）

很多作者用 AI 辅助写番茄小说，最容易踩中三个致命坑：
1. **满屏 AI 味 + 模板死循环**：破折号满天飞、旁白说教多、连续十几章换皮打脸，结果辛苦肝了 30 万字，一交签约直接弹回 **「不符合平台签约质量要求」**；
2. **写着写着严重写飘**：书名写开小店，写到 50 章跑去造机甲；东方玄幻写到 10 章蹦出“量子数据流”；
3. **手动一章章复制上传太折磨**：拆 `.docx` 报错、弹窗点到手抽筋、断更老书被锁修改、一不小心还撞上平台每日 10 万字提交上限丢稿。

| 踩坑前：裸用 AI 写模板文直接吃拒签 | 跑通本一条龙工作流后：真实番茄数据与月稿费 |
| :---: | :---: |
| <img src="./assets/before-rejected.png" width="460" alt="踩坑前：签约申请未通过通知" /> | <img src="./assets/after-earnings.jpg" width="280" alt="跑通一条龙后：番茄在读2067与月稿费数据" /> |
| *同质化模板循环 + 重度 AI 腔 → 直接消耗签约机会* | *去 AI 味 + 稳节奏日更 → 2,067 在读 · 单月稳定出稿费* |

---

## ⚡ 一条龙五阶段全自动闭环

```text
[阶段一] 爆款文风定位          [阶段二] 过签立项 & 防写飘          [阶段三] 分批写作 & 0-AI 门禁
  抽同赛道头部样章文风指纹  ──▶  连载模式 2 万字冲签策略      ──▶  7 维读者审稿打分 + 防写飘禁词扫描
  (style-fingerprint.mjs)       黄金前三章 + 四锁防跑偏总纲         deai-check.mjs 强卡 AI 腔指数 = 0
                                                                                    │
                                                                                    ▼
[阶段五] 番茄后台全自动发布 & 验收                    [阶段四] 零弹窗打包 & 纯净排版导出
  免上传弹窗 JSON 直填编辑器 · 自动建卷/改重号  ◀──   stage_fanqie_batch.py 校验打包 JSON
  自动点掉错别字/选「仅基础检测」/选「AI=否」          export_clean_docx.py 零依赖导出投稿 DOCX
  触达每日上限(code -1019)自动转「定时发布/存草稿」
```

---

## 🧩 核心功能一览

### 1. 文笔优化与去 AI 味（彻底告别“一眼 AI 味”）
- **爆款文风指纹抽取（`scripts/style-fingerprint.mjs`）**：对标同赛道头部爆款前 3 章，量化分析平均句长、短句占比、对话占比、标点密度与高频词，生成项目专属文风基线并检测后续章节是否偏离。
- **强制 `AI 腔指数 = 0` 硬门禁（`scripts/deai-check.mjs`）**：内置全量规则库（`data/rules.json`），自动抓出破折号滥用、`不是X而是Y`、三连排比、`微微/极其/仿佛/宛如/与此同时`、心理套话及单句段退化，**不压到 0 不放行**。
- **7 维编辑审稿与防写飘四锁总纲（`references/prose-and-style-guide.md`）**：锁书名简介、锁唯一世界观与零容忍禁词、锁人物与反派阶梯、锁每 6–10 章一换景反模板疲劳。
- **零依赖纯净 `.docx` 导出器（`scripts/export_clean_docx.py`）**：纯 Python 3 标准库（无需装 `python-docx`），一键输出 `黑体 H1 分章标题 + 宋体 12pt + 首行缩进两字符 + 规范中文弯引号` 的投稿级文档，清除一切 Markdown 与英文直引号残留。

### 2. 番茄过签约实战方法论（`references/fanqie-signing-guide.md`）
- **模式避坑**：新书默认走 **「连载模式」2 万字快速冲签**，避免盲赌 30 万字半连载沉没成本。
- **过收录审与标签对齐**：15 字书名避坑清单、300–450 字高转化简介三段公式、精准标签匹配防推错人群。
- **黄金前三章 & 反模板疲劳**：第 1 章 300 字入冲突 / 1,000 字亮金手指、第 3 章跑通首个完整小高潮；杜绝连续 10 章机械打脸循环。
- **送签前 7 项终检清单 + 拒签三类根因诊断**：避免盲目二投浪费有限的签约重申次数。

### 3. 番茄作家后台全自动发布与老书翻新（`references/fanqie-browser-runbook.md`）
- **免上传弹窗 JSON 桥接（`scripts/stage_fanqie_batch.py`）**：本地一次性跑完 `AI=0` + 防写飘禁词 + 副标题 ≤ 24 字校验后打包 JSON，让浏览器 Agent 直填编辑器，彻底告别 `.docx` 上传确认弹窗与解析报错。
- **已签约断更老书全面翻新**：先发 1 章解锁 `断更作品恢复连载后可修改` 权限，再按 `item_id` 批量覆盖历史章节并自动顺延修正历史重号 Bug。
- **三大弹窗全自动合规处理**：自动确认古风词错别字提示（`提交`）→ 跳过限次检测选 **`仅基础检测`** → 固定勾选 **`是否使用AI = 否`** 并核对分卷。
- **单日提交字数上限（`code: -1019`）智能兜底**：发新章触发当日上限时，自动无缝转走番茄官方**次日 `定时发布`**队列（关机也能准时放出）或自动 **`存草稿`** 零丢稿！

---

## 📦 目录结构

```text
fanqie-novel-autopilot/
├── README.md
├── LICENSE                                  # MIT License
├── THIRD_PARTY_LICENSES.md                  # 开源致谢（MAXCUK/renwei）
├── assets/                                  # 实战前后对比图
└── skills/
    └── fanqie-novel-autopilot/              # 开箱即用的标准 Agent Skill 目录
        ├── SKILL.md                         # 一条龙总控流程（五阶段规范）
        ├── data/rules.json                  # 去 AI 味规则库
        ├── resources/deai_config.json       # 默认去 AI 味配置模板
        ├── references/
        │   ├── prose-and-style-guide.md     # 【文笔优化】文风指纹 + 7维审稿 + 0-AI禁令 + 防写飘
        │   ├── fanqie-signing-guide.md      # 【过签约】2万字冲签 + 收录避坑 + 7项终检 + 拒签诊断
        │   └── fanqie-browser-runbook.md    # 【自动化】建卷/改稿/定时/限额兜底完整实操手册
        └── scripts/
            ├── style-fingerprint.mjs        # 爆款文风指纹抽取与基线对比
            ├── deai-check.mjs               # 去 AI 味硬核检测器
            ├── stage_fanqie_batch.py        # AI=0 + 禁词门禁 + 免弹窗 JSON 打包器
            ├── export_clean_docx.py         # 零依赖投稿级中文 DOCX 导出器
            └── lib/                         # 内置核心库
```

---

## 🚀 快速安装（10 秒装进你的 AI Agent）

本仓库只需要 **Node.js 18+** 与 **Python 3**（**零 `pip` / `npm` 第三方依赖**）。

### 方式 1：安装到 Antigravity（全局生效）
```bash
git clone https://github.com/jiajinchen211320-alt/fanqie-novel-autopilot.git /tmp/fna-repo
mkdir -p ~/.gemini/config/skills
cp -R /tmp/fna-repo/skills/fanqie-novel-autopilot ~/.gemini/config/skills/
rm -rf /tmp/fna-repo
```

### 方式 2：安装到 Claude Code / Cursor / Codex / 项目级 `.agents`
```bash
# Claude Code 全局技能
cp -R skills/fanqie-novel-autopilot ~/.claude/skills/

# 或放进任意写作项目根目录（Antigravity / Cursor / Codex 通用）
mkdir -p .agents/skills
cp -R skills/fanqie-novel-autopilot .agents/skills/
```

### 命令行单独使用内置脚本
```bash
# 1. 抽取爆款样章文风指纹
node skills/fanqie-novel-autopilot/scripts/style-fingerprint.mjs 样章目录/ --save 设定/文风指纹.json

# 2. 检测单章或全书 AI 腔指数（目标：0）
node skills/fanqie-novel-autopilot/scripts/deai-check.mjs 正文/第001章.md

# 3. 一键校验 AI=0 + 防写飘禁词 + 打包免弹窗发布 JSON
python3 skills/fanqie-novel-autopilot/scripts/stage_fanqie_batch.py \
  --book-id <你的BookID> \
  --chapters-dir 正文 \
  --range 1..10 \
  --mode publish \
  --volume "第一卷" \
  --forbidden "量子,数据流,仪表盘" \
  --out batch_ch1_10.json

# 4. 导出干净人味排版的投稿 DOCX（零依赖）
python3 skills/fanqie-novel-autopilot/scripts/export_clean_docx.py \
  --chapters-dir 正文 --range 1..10 --out 投稿样稿_前10章.docx
```

---

## 💬 一句话唤起一条龙（常用 Prompt 示例）

安装好 Skill 后，直接在对话里发一句话即可自动串联整套流程：

- **新书 2 万字冲签约**：  
  `用 fanqie-novel-autopilot 帮我开一本番茄都市脑洞新书冲连载 2 万字签约，先定防写飘总纲和黄金前三章，全部压到 AI 腔指数 0 后自动上传定时发布。`
- **已签约断更老书全面翻新**：  
  `用 fanqie-novel-autopilot 给我的已签约老书做一次后台体检，解锁断更锁后按统一主线重修全书并同步回番茄后台。`
- **日常连载自动存稿定时**：  
  `用 fanqie-novel-autopilot 续写下一批 8 章，逐章过 0-AI 味检测后按每天 12:00 / 18:00 挂好定时发布。`

---

## ⚠️ 合规声明与开源致谢

- 本工具仅用于**创作者本人原创/协同创作作品的文本润色、质量自检与个人账号合法发布提效**，请严格遵守番茄小说等各平台的内容创作规范与每日提交限额规则，切勿用于搬运抄袭、洗稿或绕过平台安全校验。
- 本项目的去 AI 味检测引擎与文风指纹分析脚本基于开源项目 [MAXCUK/renwei](https://github.com/MAXCUK/renwei)（MIT License）整合增强，在此向原作者致谢！完整许可声明见 [LICENSE](./LICENSE) 与 [THIRD_PARTY_LICENSES.md](./THIRD_PARTY_LICENSES.md)。
