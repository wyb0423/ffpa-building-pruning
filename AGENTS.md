# FFPA Building Pruning — Agent 开发指南

## 1. 范围与身份

本文件适用于本 Mod 根目录及全部子目录。该 Mod 是无依赖的原版建筑清理主包：

- Mod ID：`com.wyb.ffpa-building-pruning`
- Victoria 3：`1.15.*`
- 依赖：无
- 可选扩展：`com.wyb.ffpa-building-pruning-techres`

不得在主包运行时文件中引用 Tech & Res、Firefall 或其他 Mod 的数据库对象。

## 2. 开工前检查

1. 运行 `git status --short --branch`，保留用户已有修改。
2. 用 `rg --files -uu -g '!/.git/**'` 盘点文件，并同时搜索建筑 ID、effect、变量和本地化键。
3. 确认游戏版本和实际加载顺序；路径是环境输入，不写入实现。
4. 对新增建筑 ID，在原版 `common/buildings` 最终数据库中确认存在。
5. 在相同目录、脚本类别和 scope 中查找当前安装版本的工作先例。

## 3. 模块所有权

主包拥有：

- JE、两个按钮和两种通知；
- 私有/公有判定 trigger；
- 44 种原版建筑扫描；
- 启动、月度 ensure 和半年调度；
- 玩家设置、AI 默认值和同版日志补发
- 两个 optional 扩展 effect；
- 英文和简体中文本地化；
- `BUILDING_PRUNING_PORT.md`。

主包不拥有 Tech & Res 28 种建筑调用。兼容包只允许替换：

- `ffpa_prune_private_optional_buildings`
- `ffpa_prune_government_optional_buildings`

## 4. 状态与接口

以下变量和对象是存档或跨包接口，不得改名或改变含义：

- `je_ffpa_building_pruning`
- 两个 scripted button 和 notification ID；
- `ffpa_private_building_pruning_active`；
- `ffpa_government_building_pruning_active`；
- `ffpa_ai_building_pruning_initialized`；
- `ffpa_private_building_pruned_this_run`；
- `ffpa_government_building_pruned_this_run`；
- 现有扫描、判定和单建筑 effect ID；
- 两个 optional effect ID。

重复调用 `ffpa_ensure_building_pruning` 必须保留现有设置。玩家开关默认关闭，AI 默认启用。

## 5. 扫描规则

- occupancy 严格低于 20%；
- weekly profit 不高于 0；
- 未补贴；
- 私有比例分别大于 50%或不高于 50%；
- `remove_building` 删除该州该类型全部等级；
- 只在实际删除后通知；
- 私有和公有建筑集合完全一致。

基础设施、本地商品和自动重建建筑必须单独评估死循环风险，不得直接加入清单。

## 6. 扩展 hook

主扫描先移除本轮变量，再扫描原版建筑，然后调用 optional effect，最后统一发送通知并清理本轮变量。兼容包不得复制通知收尾或调度。

当前 optional hook 是单槽接口；增加第二个兼容包前必须设计显式多扩展聚合，不得让多个 `REPLACE:` 相互覆盖。

### 防止重复执行和跨州误判

- 调整 `ffpa_ensure_building_pruning` 前，核对日志是否可能已登记但尚未激活。读档后缺日志、日志未激活、日志活动和 AI 已初始化分别测试。连续两次执行后，玩家开关、实例数和 AI 设置必须稳定。
- 在 `every_scope_state` 内用同一建筑实例同时验证类型、雇佣率、利润、补贴和私有比例。国家只记录本轮命中情况。不要在一个州完成持有检查，再对另一个州或无条件分支执行 `remove_building`。
- 用两州同类建筑及同州不同类建筑交叉测试。连续两轮只让第一轮命中，检查第二轮没有重复删除、残留标记或额外通知。对新类型再观察是否会被原生逻辑立即重建。

## 7. 验证

按 [README](README.md#离线验证) 运行 `tests/check_pruning.py`，主包独立验证和组合验证分开执行。

- metadata 可解析且 relationships 为空；
- 44 个建筑 ID 全部存在于原版 1.15；
- 私有与公有清单各 44 项、顺序一致、无重复
- 主包没有 Tech & Res 建筑 ID；
- 两个 optional effect 在无兼容包时为安全 no-op；
- 英文/简体中文键集合一致并保留 UTF-8 BOM；
- 脚本括号、字符串和顶层结构正常；
- `git diff --check` 无新增空白错误。

游戏内分别验证新游戏、同版读档、立即扫描和半年扫描，并从日志区分加载、解析、调度、判定、删除和最终状态。

## 8. Git 与交付

完成已批准的改动后提交。仅在用户要求时推送。交付时列明修改文件、接口、同版读档范围、静态与实机验证情况及工作树状态。
