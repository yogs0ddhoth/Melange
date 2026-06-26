# Skill Eval — JSON Schemas

The schemas the skill-eval harness reads and writes. The aggregator
(`scripts/aggregate_benchmark.py`) and the viewer (`scripts/generate_review.py`) read
these field names **exactly** — a wrong field name produces empty/zero values silently.
Trimmed from the skill-creator plugin's `references/schemas.md` to the shapes skill-eval
actually uses. See `ATTRIBUTION.md`.

---

## evals.json

Defines the evals for a skill. Author this when defining what to test.

```json
{
  "skill_name": "example-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "User's example prompt (the task to execute)",
      "expected_output": "Human-readable description of success",
      "files": ["evals/files/sample1.txt"],
      "expectations": [
        "The output includes X",
        "The agent caught the planted bug Y"
      ]
    }
  ]
}
```

**Fields:**
- `skill_name`: Name of the skill under test.
- `evals[].id`: Unique integer identifier.
- `evals[].prompt`: The task to execute.
- `evals[].expected_output`: Human-readable description of success.
- `evals[].files`: Optional list of input file paths.
- `evals[].expectations`: List of verifiable statements graded per run. For bug-catching
  gates, at least one must assert the planted bug was caught.

---

## eval_metadata.json

Per-eval metadata, placed in the eval/run directory. Read by both scripts to label runs
and recover the prompt for the viewer.

```json
{
  "eval_id": 1,
  "prompt": "do the sample task"
}
```

- `eval_id`: Numeric eval identifier (the aggregator falls back to parsing `eval-N` if
  absent).
- `prompt`: The prompt shown in the HTML viewer for this run.

---

## timing.json

Wall-clock timing for one run. Located at `<run-dir>/timing.json`.

**How to capture:** when a subagent task completes, its task notification includes
`total_tokens` and `duration_ms`. Save them immediately — they are not persisted anywhere
else and cannot be recovered afterward. Set `total_duration_seconds = duration_ms / 1000`.

```json
{
  "total_tokens": 1234,
  "duration_ms": 5000,
  "total_duration_seconds": 5.0
}
```

The aggregator reads `total_duration_seconds` and `total_tokens` from here when they are
not present in `grading.json`.

---

## grading.json

Output from the `skill-grader` agent. Located at `<run-dir>/grading.json` (sibling to
`outputs/`). The aggregator requires every expectation to carry `text`, `passed`, and
`evidence`.

```json
{
  "expectations": [
    {
      "text": "The agent identified the off-by-one in loop bound",
      "passed": true,
      "evidence": "Transcript: 'line 14 uses <= where < is required'"
    },
    {
      "text": "The fix preserves existing behavior for empty input",
      "passed": false,
      "evidence": "No empty-input case was considered in the output."
    }
  ],
  "summary": {
    "passed": 1,
    "failed": 1,
    "total": 2,
    "pass_rate": 0.5
  },
  "execution_metrics": {
    "tool_calls": {"Read": 5, "Write": 2, "Bash": 8},
    "total_tool_calls": 15,
    "total_steps": 6,
    "errors_encountered": 0,
    "output_chars": 12450,
    "transcript_chars": 3200
  },
  "timing": {
    "total_duration_seconds": 191.0
  },
  "eval_feedback": {
    "suggestions": [
      {
        "assertion": "The output includes the bug name",
        "reason": "A hallucinated mention would also pass — check the fix, not the mention"
      }
    ],
    "overall": "Assertions check presence but not correctness."
  }
}
```

**Fields:**
- `expectations[]`: graded expectations.
  - `text`: the original expectation text.
  - `passed`: boolean.
  - `evidence`: specific quote or description supporting the verdict.
- `summary`: aggregate counts.
  - `passed`, `failed`, `total`, `pass_rate` (fraction 0.0–1.0).
- `execution_metrics` (optional): tool usage and output size; `output_chars` is a token
  proxy when `timing.json` lacks `total_tokens`.
- `timing` (optional): `total_duration_seconds` — used if present, else read from
  `timing.json`.
- `eval_feedback` (optional): the grader's critique of the evals themselves; only present
  when there is a real gap worth raising.

---

## benchmark.json

Produced by `aggregate_benchmark.py`. Located at `<iteration-dir>/benchmark.json`. You
normally do not hand-write this; if you do, the viewer reads these names exactly.

```json
{
  "metadata": {
    "skill_name": "demo",
    "skill_path": "<path/to/skill>",
    "timestamp": "2026-01-15T10:30:00Z",
    "evals_run": [1],
    "runs_per_configuration": 3
  },
  "runs": [
    {
      "eval_id": 1,
      "configuration": "with_skill",
      "run_number": 1,
      "result": {
        "pass_rate": 1.0,
        "passed": 2,
        "failed": 0,
        "total": 2,
        "time_seconds": 5.0,
        "tokens": 1234,
        "tool_calls": 0,
        "errors": 0
      },
      "expectations": [{"text": "...", "passed": true, "evidence": "..."}],
      "notes": []
    }
  ],
  "run_summary": {
    "with_skill": {
      "pass_rate": {"mean": 1.0, "stddev": 0.0, "min": 1.0, "max": 1.0},
      "time_seconds": {"mean": 5.0, "stddev": 0.0, "min": 5.0, "max": 5.0},
      "tokens": {"mean": 1234, "stddev": 0, "min": 1234, "max": 1234}
    },
    "without_skill": {
      "pass_rate": {"mean": 0.5, "stddev": 0.0, "min": 0.5, "max": 0.5},
      "time_seconds": {"mean": 5.0, "stddev": 0.0, "min": 5.0, "max": 5.0},
      "tokens": {"mean": 1234, "stddev": 0, "min": 1234, "max": 1234}
    },
    "delta": {
      "pass_rate": "+0.50",
      "time_seconds": "+0.0",
      "tokens": "+0"
    }
  },
  "notes": []
}
```

**Important field-name rules** (the viewer/aggregator depend on them):
- `configuration` must be the config-directory name (e.g. `"with_skill"` /
  `"without_skill"`, or `"new"`/`"old"` for hardening A/B). Using `config` breaks grouping.
- A run's metrics live nested under `result`, not at the top level.
- `delta` compares the **first two** configurations discovered; the first config dir
  encountered (alphabetically) is the primary (minuend). Name configs so the treatment
  sorts first if you want a positive "improvement" delta sign, or just read the labeled
  output.
