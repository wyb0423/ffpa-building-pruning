# FFPA — Low-Workforce Building Pruning

无依赖的 Victoria 3 低人力亏损建筑清理 Mod。玩家可以分别控制多数私有和多数公有经济建筑；AI 国家默认启用两类清理。

## 运行规则

- 玩家两个开关默认关闭，启用时立即扫描一次。
- 此后仅在和平时期每半年扫描。
- 建筑必须同时满足：等级大于 0、雇佣率严格低于 20%、周利润不高于 0、未接受补贴。
- 私有扫描要求私有所有权比例大于 50%，公有扫描要求不高于 50%。
- 命中后使用 `remove_building`，删除该州中该类型建筑的全部等级，不是降低一级。
- 只有本轮实际删除过建筑才发送通知。

铁路、港口、城市中心、贸易中心、所有权建筑、政府与军事建筑、纪念碑、生计建筑及关键本地基础设施不在清理范围内。

## 原版覆盖

主 Mod 只引用 Victoria 3 1.15 原版数据库中的 44 种普通经济建筑：17 种制造业、16 种农业和种植园、11 种采掘及其他建筑。

本 Mod 的 `.metadata/metadata.json` 没有依赖关系；不安装 Tech & Res、Firefall 或其他 Mod 也可运行。

## 可选兼容

安装 Tech & Res 时，可额外启用 `FFPA — Building Pruning: Tech & Res Compatibility`。兼容包在同一条扫描状态机中增加 28 种 Tech & Res 建筑，不复制按钮、调度或通知。

推荐顺序：

```text
Victoria 3 → Tech & Res（可选）→ 本 Mod → Tech & Res Compatibility（可选）
```

## 存档兼容

本 Mod 保留旧版 Personal Preferences Adapter（现 `FFPA — Firefall Flavor Pack`）使用的 JE、按钮、通知、effect 和变量 ID。旧存档启用本 Mod 后会继续读取玩家开关和 AI 初始化状态；月度 ensure 只补缺失内容，不重置设置。

详细来源、规则、覆盖清单和保护性排除见 `BUILDING_PRUNING_PORT.md`。
# ffpa-building-pruning
