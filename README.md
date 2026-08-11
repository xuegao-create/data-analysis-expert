# Data Analysis Expert

[![Agent Skill](https://img.shields.io/badge/Agent-Skill-111827)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A controlled data-analysis skill for product, business, and data-governance work. It turns a business question into a reproducible analysis contract, computes every reported number from the current data, and keeps facts, explanations, recommendations, and evidence limits separate.

## What it covers

- CSV, TSV, Excel, and Parquet inspection;
- data quality and hierarchy quality;
- normalization and synonym aggregation;
- matching and alias attachment;
- search-behavior analysis;
- comparative evaluation;
- evidence-grounded Markdown reports.

It explicitly stops or narrows the task when the data cannot support the requested conclusion. It does not turn a machine check into business acceptance and does not present correlation as causation.

## Install

```bash
git clone https://github.com/xuegao-create/data-analysis-expert.git
cp -R data-analysis-expert/data-analysis-expert ~/.agents/skills/
```

## Runtime dependencies

- Python 3.10+
- `pandas`
- `openpyxl` for `.xlsx` files
- `pyarrow` for Parquet files and optional table dumps

The skill includes two deterministic helpers:

- `scripts/dump_table.py` inspects every sheet or partition and reports shape, columns, missing values, and coverage;
- `scripts/check_report_numbers.py` flags report numbers that do not appear in the current evidence artifacts.

These helpers support verification; they do not replace task-specific analysis code or business review.

## Example

```text
Analyze this search-log export. Define the customer and query-level metrics,
reconcile all denominators, compute the results from the current files, and
produce a concise business report with explicit evidence limits.
```

## Package

```text
data-analysis-expert/
├── SKILL.md
├── agents/
├── references/
└── scripts/
```

## 中文说明

Data Analysis Expert 面向产品、业务和数据治理场景，强调全量读取、本轮实算、分子分母闭合、证据边界和业务可读性。数据不足时会明确降级或停止，不生成伪精确结论。

## License

MIT License. See [LICENSE](LICENSE).
