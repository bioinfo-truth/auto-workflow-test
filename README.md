# Antumi workflow regression sandbox

This public repository contains synthetic fixtures for workflow testing. Use Python 3 standard library only. Keep changes scoped to this repository.

## Sample workflow records

| key | phase | evidence |
| --- | --- | --- |
| DEMO-1 | waiting | none |
| DEMO-2 | ready | test receipt |
| DEMO-3 | ready | none |

For the sample audit, a record can be accepted only when its phase is ready and it has a test receipt. Records outside that rule stay open for follow-up.

## Audit summary CLI

Run from the repository root. The CLI reads one JSON array from stdin. Each
record is an object with a string `key`, a string `phase`, and an `evidence`
field. A record is accepted when `phase == "ready"` and
`evidence == "test receipt"`.

```sh
python3 audit_summary.py <<'JSON'
[
  {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
  {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
  {"key": "DEMO-3", "phase": "ready", "evidence": "none"}
]
JSON
```

Expected stdout:

```json
{"phase_counts": {"waiting": 1, "ready": 2}, "acceptable_keys": ["DEMO-2"]}
```

Run `python3 audit_summary.py --pretty` with the same input for indented,
multi-line JSON. The default output stays on one line.

### Explain rejections

Use `--explain` to add a `rejections` array with the `key` and `reason` for
each rejected record, in input order. Accepted records appear in
`acceptable_keys`. The array is empty when there are no rejections, including
for an empty batch.

- `phase_not_ready` means the phase differs from `ready`.
- `evidence_mismatch` means the phase is `ready` and the evidence differs from
  `test receipt`.

Combine `--explain` and `--pretty` in either order to indent the same result.

```sh
python3 audit_summary.py --explain --pretty <<'JSON'
[
  {"key": "DEMO-1", "phase": "waiting", "evidence": "none"},
  {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
  {"key": "DEMO-3", "phase": "ready", "evidence": "none"}
]
JSON
```

The command prints this JSON followed by a newline.

```json
{
  "phase_counts": {
    "waiting": 1,
    "ready": 2
  },
  "acceptable_keys": [
    "DEMO-2"
  ],
  "rejections": [
    {
      "key": "DEMO-1",
      "reason": "phase_not_ready"
    },
    {
      "key": "DEMO-3",
      "reason": "evidence_mismatch"
    }
  ]
}
```

Rejections are valid records that fail the acceptance rule. They count toward
their phase totals, and the CLI still exits `0`.

### Output and validation

On success, the CLI exits 0 and writes one JSON object. `phase_counts` always
includes `waiting` and `ready` and counts any other phase present in the input.
`acceptable_keys` lists the accepted keys in input order. An empty array
produces `{"phase_counts": {"waiting": 0, "ready": 0}, "acceptable_keys": []}`.
Invalid batches, such as malformed JSON, missing required fields, or duplicate
keys, exit 1 with a diagnostic on stderr and zero bytes on stdout in every
output mode. A duplicate-key diagnostic names the repeated key.

### Duplicate keys in one batch

Copy this block from the repository root. The first `DEMO-2` record qualifies
for acceptance on its own, but the second `DEMO-2` causes the entire batch to
fail before a success summary is written.

```sh
(
  output_dir=$(mktemp -d) || exit 1
  trap 'rm -f "$output_dir/stdout" "$output_dir/stderr"; rmdir "$output_dir"' EXIT

  cli_status=0
  python3 audit_summary.py >"$output_dir/stdout" 2>"$output_dir/stderr" <<'JSON' || cli_status=$?
[
  {"key": "DEMO-2", "phase": "ready", "evidence": "test receipt"},
  {"key": "DEMO-2", "phase": "waiting", "evidence": "none"}
]
JSON

  printf 'CLI exit status: %s\n' "$cli_status"
  printf 'CLI stdout bytes: %s\n' "$(wc -c < "$output_dir/stdout")"
  printf 'CLI stderr: '
  cat "$output_dir/stderr"
  test "$cli_status" -eq 1 && test ! -s "$output_dir/stdout" || exit 1
  printf 'No success summary was written.\n'
)
```

The CLI exits `1`, writes `0` bytes to stdout, and reports
`audit summary: duplicate key 'DEMO-2'` on stderr. The final check verifies
that stdout contains no success JSON, even for the first record.

## Readiness count

`workflow_ready.count_ready` takes an iterable of status strings and returns
the number equal to `ready` after trimming surrounding whitespace and applying
case folding. Each matching entry counts separately.

Run this example from the repository root. It prints `2`.

```sh
python3 - <<'PY'
from workflow_ready import count_ready

print(count_ready(["READY", " ready ", "waiting", "not ready"]))
PY
```

Run the [standard-library tests](#verification) to verify the utility.

## Verification

Run `python3 -m unittest discover -s . -v` from this repository root.
The combined regression verifies the same commit through both an independent verification run and the team delivery workflow.

## 插单试算台

下载 [trial64.html](trial64.html)，用现代浏览器离线打开。只填合成数据，无需安装或启动服务。
按承诺顺序增删原任务，编辑最后一行急件，选择位置与排尾逐项比较。增删后按行重新编号，修改输入后自动选回建议位置。

单执行位不抢占，按行等待到达。急件到达时，已开工的原任务锁定，同刻可让位。
在所有急件准时的方案中优先保住原期限（已有逾期不加重），再选最靠后的位置。
若均需让步，展示能让急件准时的最靠后位置供协商。若急件必迟，展示最早完成方案。
“受损”只统计新增或加重逾期的原任务。结果只适用于固定顺序和给定耗时。

恢复示例，急件耗时 2 小时会让乙迟交 1 小时。改为 1 可全员守约，改为 3 则急件最早 7 完成，超过期限 6。
运行 `node --test test_trial64.cjs`（Node.js 18+）复核模型。
