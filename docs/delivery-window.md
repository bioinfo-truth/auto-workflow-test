# 离线查看交付时限

用浏览器直接打开仓库根目录的 `window_demo.html`，在“合成示例”下拉框中切换示例。页面离线展示内置汇总，不会自动读取 Python 输出。

## 看懂统计结果

`delivery_window_demo.py` 中的 `window_summary(rows, limit)` 逐条比较记录的耗时 `seconds` 和时限。满足 `seconds <= limit` 就算达标，重复记录分别计数。按 `window_contract.json` 的定义，`total` 是交付总数（条），`within` 是时限内完成数（条），`limit` 是交付时限（秒）。

以 5 秒为限，`[0, 5, 5, 9]` 中的 0 秒和两个 5 秒都达标，只有 9 秒超时。

| 合成示例 | 耗时（秒） | 交付总数 | 时限内完成 | 进度条 |
| --- | --- | --- | --- | --- |
| 常规交付 | `[0, 5, 5, 9]` | 4 条 | 3 条 | 75% |
| 无记录 | `[]` | 0 条 | 暂无交付记录 | 隐藏 |
| 全部超时 | `[6]` | 1 条 | 0 条 | 显示为 0% |

## 用 Python 复核

在仓库根目录运行以下命令。输出顺序与表格一致，后两组的 `within` 都是 0，可用 `total` 区分是否有记录。

```sh
python3 - <<'PY'
from delivery_window_demo import window_summary

for times in ([0, 5, 5, 9], [], [6]):
    rows = [{"seconds": t} for t in times]
    print(window_summary(rows, 5))
PY
```
