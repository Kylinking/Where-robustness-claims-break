# D2 来源组映射与近重复 pilot

日期：2026-12-15。范围：`Turbid-floater` 的 2,998 张图、`datasets/local/turbid/from_*` 的 10,222 张原始来源图、当前 D2 split。只做审计，没有重训，没有改稿。

## 1. 做法

- 用 `pilot_d2/build_pilot.py` 做两件事：
  1. 把每张 D2 图对到本地原始来源：先 MD5 精确匹配，再用文件名规范化（空格/连字符/下划线、Roboflow 后缀、时间戳、`图片N`、`Screenshot` 等）和 dHash 消歧；输出 `source_mapping.csv`。
  2. 对 D2 全量算 64-bit dHash；在汉明距离 0、≤2、≤3 三种阈值下做连通分量聚类，检查有多少近重复簇跨当前 train/val/test；输出 `near_duplicate_clusters.csv`。
- 原始来源只覆盖 `datasets/local/turbid/from_*` 与 `Turbid-floater` 本体的 10,222 张图；没有外部来源元数据。

## 2. 来源映射结果

| 指标 | 结果 |
|---|---|
| D2 图 | 2,998 |
| 能对到本地原始来源 | 2,691（89.8%） |
| MD5 精确匹配 | 400 |
| 对不上 | 307（10.2%） |

| 来源家族 | 图片数 | 组类型 |
|---|---|---|
| from_Cheng_2021_ICCV（FloW-Img） | 949 | public_dataset，无视频组映射 |
| from_baidu | 727 | web，单图或同源图 |
| from_China（IWHR） | 423 | public_dataset，无视频组映射 |
| from_google | 316 | web，单图或同源图 |
| from_ji | 173 | sequence，可按 `useful_*` / `pfw*` 分组 |
| from_kunming | 103 | sequence，可按时间戳分组 |
| unmapped | 307 | 未知 |

按可用于分组的组类型：

| 组类型 | 图片数 | 说明 |
|---|---|---|
| sequence | 276（9.2%） | 只有 from_ji 和 from_kunming 有可恢复序列号 |
| public_dataset | 1,372（45.8%） | FloW-Img 与 IWHR；本地无视频/序列 ID |
| web | 1,043（34.8%） | 百度/谷歌等网页图；没有来源视频 |
| unmapped | 307（10.2%） | 本地原始池中找不到 |

**结论：纯来源组 A 在当前发布物里做不出来。** 真正有视频/序列组 ID 的只有 276 张（9.2%）；1,372 张来自 FloW-Img 与 IWHR，本地没有视频 ID；1,043 张是网页图；307 张无法回溯。即使把剩余图对到“来源文件夹”，那也只是百度/谷歌/公开数据集这种平台级分组，不是视频来源组，不能支撑 “source group”。要补 FloW-Img/IWHR 的视频 ID，需要外部数据集元数据或手工/视觉分组，已超出 1 到 2 天 pilot。

## 3. 近重复簇与当前 split

| dHash 阈值 | 簇数 | 跨当前 split 的簇 |
|---|---|---|
| 0 | 2,868 | 6 |
| ≤2 | 2,752 | 28 |
| ≤3 | 2,676 | 48 |

阈值 0 的 6 个跨 split 簇包括：

- `ji_1`（val）与 `ji_2`、`ji_5`、`ji_6`、`ji_7`（train）在同一簇。
- `ji_1`（val）与 `ji_3`、`ji_4`、`ji_5`（train）在另一簇。
- `000229`（train）与 `000690`（val）；`0798`、`2951`（train）与 `2989`（val）；`0907`（val）与 `2980`（train）；还有一个 train/test 的 hash 对。

`ji_1` 与 `ji_3` 的 64-bit dHash 距离为 0；缩到 320×180 后平均绝对像素差为 2.8/255；来源都是 `from_ji/useful_3`。阈值 0 簇只有 6 个跨 split，但阈值放宽到 ≤2 就有 28 个；当前按 `.rf.` 前缀分的 2,029 组只保证前缀不跨，不能保证近重复不跨。

## 4. 结论与下一步

1. **纯 A（重做来源组并重训）不可行**：本地发布物不足以恢复 FloW-Img/IWHR 的视频组，网页图也没有来源视频；1 到 2 天只能做到平台级/部分序列级映射，不能诚实地写 “source group”。
2. **A′（近重复聚类重训）可行**：用 dHash≤2（或 ≤3，加 SSIM/人工抽查）把 2,998 张图聚成 2,752（或 2,676）组，按组重做 70/15/15 split，重训 D2 的 YOLOv8n、YOLOv11n、YOLOv12n，重评 15 条件、Table 7、Fig. 4、r。代价是重训约 10 到 12 小时、重写约 1 到 2 周；论文主张要从 “source group” 改成 “near-duplicate cluster control”。
3. **B（D2 退出主结论）**：3 到 5 天，把两域贡献降为单域；不需要重训。

按发表概率：**A′ > B 彻底版 > B 温和版**；纯 A 已经因数据不可恢复而排除。A′ 的贡献仍比 B 大，但不如原计划的纯 A；如果导师/审稿人要求严格的视频来源组，只能 B 或换数据。

## 5. 产物

- `pilot_d2/build_pilot.py`：本次映射与聚类脚本。
- `pilot_d2/source_mapping.csv`：2,998 行，含当前 split、来源家族、来源路径、匹配方式、候选组。
- `pilot_d2/near_duplicate_clusters.csv`：2,998 行，含 dHash 0/2/3 簇号、簇大小、是否跨 split。
- `pilot_d2/summary.txt`：机器可读的汇总。
