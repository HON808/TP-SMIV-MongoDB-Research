# Execution Evidence

This directory contains genuine execution screenshots
and figures supporting the TP-SMIV research report.

## Contents

- screenshots/: Actual source code execution and outputs.
- figures/: Graphs generated from experimental results.

## Recorded Results

Original experimental results are retained in
[05_results](../05_results/).

Subsequent reproduction results are distinguished
from the original experimental outputs.

The original research version is preserved under
Git commit d9e0234 and tag original-experiments-d9e0234.

## Original and Reproduction Experiments

The primary experimental results reported in this study
were obtained on 10 December 2026.

Subsequent reproduction experiments were conducted from
18 December 2026 to verify the functionality and
reproducibility of the reorganised repository.

Execution screenshots document these reproduction
experiments. Performance measurements may vary due to
runtime conditions.

The original experimental results remain the primary
source for the tables and figures in the research report.

## Reproduction Verification Summary

Reproduction date: 18 December 2026

| Verification | Result |
|---|---|
| Heterogeneous dataset reproduction | All four JSON files identical |
| Application-only compiled ablation | 55,000 correct operations |
| MongoDB end-to-end benchmark | 38,500 correct operations |
| Document complexity benchmark | 60,000 operations, zero correctness errors |
| Integrated MongoDB adapter | 124/124 tests passed |
| Concurrency control | 138/138 tests passed |
| Trusted validation state | 27/27 tests passed |
| Total functional tests | 289/289 passed |
| Original CSV and JSON files verified | 102 |
| Original result differences | 0 |

## Reproduction Result Locations

- [Compiled Ablation](../05_results/reproduction_20261218/ablation_compiled/20261218_014435_079709/)
- [MongoDB End-to-End](../05_results/reproduction_20261218/mongodb_end_to_end/20261218_014829_748286/)
- [Document Complexity](../05_results/reproduction_20261218/document_complexity/20261218_021132_609655/)
- [Functional and Equivalence Tests](../05_results/reproduction_20261218/)
- [Full Application Validation](../05_results/reproduction_20261218/full_validation/20261218_013304_477376/)
- [Native MongoDB Validation](../05_results/reproduction_20261218/native_mongodb/20261218_012924_468210/)

The reproduction experiments preserve validation correctness
while runtime performance measurements may vary.

The primary report uses the original 10 December 2026 results.

Original research version:
https://github.com/HON808/TP-SMIV-MongoDB-Research/tree/original-experiments-d9e0234

