# Data Analysis Expert

> **Make every business conclusion traceable to the data, denominator, and calculation that produced it.**
>
> **让每个业务结论都能追溯到数据、口径和计算，而不是停在一张漂亮报表上。**

[![Agent Skill](https://img.shields.io/badge/Agent-Skill-111827)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A polished report can still be analytically unsafe. The wrong grain, a drifting denominator, a partial file read, or a number copied from an earlier report can survive formatting and become a business decision.

Data Analysis Expert turns the question into an explicit analysis contract before interpreting the result: scope, unit of analysis, metric definitions, denominators, risks, and acceptance conditions. It then reads the current data in full, computes reproducible evidence artifacts, checks the report's numbers against that evidence, and refuses conclusions the data cannot support.

## The value

The result is not merely an analysis that runs. It is an auditable chain from business question to calculation to conclusion—where facts, explanations, recommendations, and evidence limits remain distinct, and every reported number can be independently recalculated.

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

Data Analysis Expert 防止“报表很漂亮，但数字无法复算”。它先把业务问题冻结为分析合同，明确范围、粒度、指标、分子分母和风险，再基于本轮数据全量读取、重新计算并核对报告数字。交付物不是孤立结论，而是从业务问题到计算证据再到建议的完整链路；数据不足时明确降级或停止，不制造伪精确答案。

## License

MIT License. See [LICENSE](LICENSE).
