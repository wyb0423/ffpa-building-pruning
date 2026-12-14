# FFPA — Low-Workforce Building Pruning

适用于 Victoria 3 1.15 的独立建筑清理 Mod。玩家分别控制多数私有和多数公有建筑，AI 国家默认启用两类清理。

## 运行规则

- 玩家两个开关默认关闭，启用时立即扫描一次。战争期间不能切换。
- 此后仅在和平时期每半年扫描。
- 仅清理等级大于 0、雇佣率严格低于 20%、周利润不高于 0 且未接受补贴的建筑。招聘失败和施工状态不参与判定。
- 私有扫描要求私有所有权比例大于 50%，公有扫描要求不高于 50%。
- 命中后使用 `remove_building` 删除该州中该类型建筑的全部等级。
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

## 更新后怎样检查扫描

用存档副本做对照。手动启用会立即扫描，命中后移除该州该类型的全部等级。先记下实际州、建筑等级、补贴、周利润、雇佣率和私有比例。

| 案例 | 其他条件均满足时的预期 |
|---|---|
| 雇佣率恰为 20%，或已接受补贴 | 两类扫描都保留 |
| 雇佣率低于 20%，周利润等于零，私有比例恰为 50% | 只进入公有扫描 |
| 同一类型位于两个州，只有一州符合条件 | 只移除符合条件的那一州 |
| 刚清理完，同类型仍为空 | 下一轮不会再次移除，也不会沿用上次通知 |

以新局开始，同一版另存重读。确认玩家设置保留、日志没有重复。用和平时期的半年扫描复查，区分按钮立即触发与定期调度。

## 离线验证

启动和每月刷新只补齐玩家日志或初始化 AI 设置。下列命令依次检查独立主包、主包加 Tech & Res 扩展和实际播放集。在主包根目录运行。`GAME` 指向游戏数据目录，`TECHRES` 和 `EXT` 指向两个对应的 Mod 根目录，`LOAD` 指向启用这两个包的 `content_load.json`。

```sh
python3 tests/check_pruning.py --game-root "$GAME"
python3 tests/check_pruning.py --game-root "$GAME" --techres-root "$TECHRES" --extension-root "$EXT"
python3 tests/check_pruning.py --game-root "$GAME" --load-order "$LOAD" --extension-root "$EXT"
```

清单来源和保护范围见[建筑清理移植记录](BUILDING_PRUNING_PORT.md)。
