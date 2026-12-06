# FFPA — Low-Workforce Building Pruning 全面大翻修计划

- 日期：2026-12-06
- 适用仓库：`ffpa-building-pruning`（`com.wyb.ffpa-building-pruning`）
- 对标范式：`2050-firefall-myflavor` 统一风格总纲（`docs/agent-style-guide.md`）、自制美术规范（`2026-12-03` + `12-04` 返工增补）与 12-05 工具类分层处理原则
- 配套美术规格书：[docs/superpowers/specs/2026-12-06-building-pruning-art-spec.md](../specs/2026-12-06-building-pruning-art-spec.md)
- 工程红线：**不修改任何拆除阈值（雇佣率 < 20%、周利润 ≤ 0、未补贴）、豁免建筑白名单、和平期半年扫描机制或 `ffpa_private_building_pruning_active` / `ffpa_government_building_pruning_active` 存档变量键名**。

---

## 1. 现状诊断与核心偏差

本仓库属于**纯功能性 QoL 工具 Mod**，共 10 个双语本地化键（`ffpa_building_pruning_l_*.yml`），含 1 条日志（`je_ffpa_building_pruning`）、2 个开关按钮与 2 条清理通知：

1. **文风与排版偏差（按分层处理原则）**：
   - `je_ffpa_building_pruning_reason` 为一整段 150 字无换行的说明文本，判定条件、执行时机、豁免清单混作一团，且存在小写 `#n 0#!`（新规范统一用大写 `#N` 与 `#V`）；
   - 两个按钮的 `_desc` 文本几乎完全逐字镜像，使用 `#warning` 标签（需核实原版深色语义高亮统一写法，优先用 `#N` 警示“整栋拆除”这一不可逆风险）；
   - 按“分层处理”原则：保持克制、准确、零歧义的工具说明，不强行编造冗余故事，重点提升结构层次、风险醒目度、原版深色高亮一致性与中英双语自然度。
2. **表现层与可见条件核查**：
   - 经代码审计：`ffpa_building_pruning_buttons.txt` 中 `has_variable` 仅位于 `selected = { ... }`（控制开关高亮态），`possible = { is_at_war = no }` 为原生可读条件，零玩家可见裸变量。
3. **美术资产缺口**：
   - `je_ffpa_building_pruning` 当前借用原版 `gfx/interface/icons/map_mode_icons/production.dds`，与 `ffpa-techres-auto-pm-adapter` 完全撞图。配置 1 个专属 B 类日志图标（前缀 `ffbp_`）。

---

## 2. 分层改造方案

### 2.1 双语语言与排版重写（Gemini 执行）

| 文本槽位 | 改造要点 |
|---|---|
| `je_ffpa_building_pruning_reason` | 重构为清晰的三段式工具面板文案：1) 一句定位（分别启停多数私有与多数公有经济建筑的和平期半年清理，AI 默认全开）；2) `#header 拆除判定` 明确列出雇佣率严格低于 `#V 20%#!`、周利润不高于 `#N 0#!`、未接受补贴（整栋拆除全部等级）；3) `#lore` 尾注列出豁免设施类别与和平期限制。 |
| 两个开关按钮 `_desc` | 以精炼结构交代开关范围，用 `#N` 明确警示“启用即刻扫描并整栋拆除（非降级）”，并以 `#lore` 尾注提醒补贴保护与战时锁定。 |
| 两条通知 `_name` / `_desc` | 统一高光标签（`#V 20%#!`、`#N`）与双语表达，简洁明确。 |

### 2.2 美术资产接入映射（共 1 件，详见配套 Art Spec）

- 源文件落盘目录：`Victoria 3/mod/ffpa-art-src/ffpa-building-pruning/icons/`
- 成品 `.dds` 路径（本仓库 `gfx/` 下独立命名空间 `ffbp_`）：

| 资产 ID | 类别 | 游戏内 `.dds` 路径 | 接入目标 |
|---|---|---|---|
| `ffbp_icon_building_pruning` | B 图标 | `gfx/interface/icons/ffbp_icons/ffbp_icon_building_pruning.dds`（150×150 BGRA32） | `common/journal_entries/ffpa_building_pruning_je.txt` 的 `icon = ...` |

---

## 3. 执行步骤与验证清单

1. **阶段 A（与 GPT Image 生图并行）**：
   - 重写 `localization/simp_chinese/ffpa_building_pruning_l_simp_chinese.yml` 与 `localization/english/ffpa_building_pruning_l_english.yml`（UTF-8 BOM、键值 100% 对齐、格式标签闭合）；
   - 核对脚本与 `git diff --check`。
2. **阶段 B（GPT Image 交付 PNG 后）**：
   - 质检 `ffpa-art-src/ffpa-building-pruning/icons/ffbp_icon_building_pruning.png`（600×600 RGBA、实心覆盖率 25%–40%、主体 alpha 255、暖黄铜一致、24 px 清晰可辨、无文字）；
   - 转换为 `150×150` BGRA32 `.dds` 写入 `gfx/interface/icons/ffbp_icons/` 并更新 `ffpa_building_pruning_je.txt`；
   - 静态核验路径存在性与 `git diff --check`，记录待实机视觉验收项。
