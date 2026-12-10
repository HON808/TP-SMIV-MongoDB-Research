\# TP-SMIV: Schema-Aware Incremental Integrity Validation in MongoDB



\## Project Overview



This research proposes a Two-Phase Schema-Aware Multi-Layer Integrity Validation (TP-SMIV) framework for nested JSON documents in MongoDB.



The framework aims to improve application-specific integrity violation detection and reduce unnecessary validation operations through schema-aware rule profiling and nested field-path dependency-based rule selection.



\## Academic Information



\- University: Sunway University

\- Module: SEG2102 Database Management Systems

\- Assessment: Group Final Assessment

\- Research Area: NoSQL Data Integrity and Validation Optimisation



\## Research Objectives



1\. Investigate the capabilities and limitations of existing JSON data quality management approaches.

2\. Design and implement a schema-aware multi-layer integrity validation framework for MongoDB.

3\. Develop a nested field-path dependency-based rule selection mechanism for incremental document updates.

4\. Evaluate the effectiveness, efficiency and scalability of the proposed framework through controlled comparative experiments.



\## Baseline Framework



This research adopts JsonCurer as an existing JSON data quality management baseline.



\- Paper: JsonCurer: Data Quality Management for JSON Based on an Aggregated Schema

\- DOI: https://doi.org/10.1109/TVCG.2024.3388556

\- Original repository: https://github.com/changevis/JsonCurer



\## Proposed Framework Components



1\. Schema-Aware Rule Profiling (SRP)

2\. Nested Field-Path Dependency Index (NFDI)

3\. Incremental Multi-Layer Validation (IMV)



The proposed framework incorporates structural, domain, semantic, entity and referential integrity validation.



\## Repository Structure



| Directory | Description |

|---|---|

| 01\_baseline | Original framework reproduction and baseline scripts |

| 02\_datasets | Synthetic datasets, data generation and ground truth |

| 03\_proposed\_framework | Proposed TP-SMIV implementation |

| 04\_mongodb | MongoDB configuration and native integrity constraints |

| 05\_experiments | Comparative experimental scripts |

| 06\_results | Raw and processed experimental results |

| 07\_visualisation | Research figures and visualisation scripts |

| 08\_documentation | Technical and research documentation |



\## Comparative Methods



\- M1: Original JsonCurer

\- M2: Native MongoDB Validation

\- M3: Full Multi-Layer Validation

\- M4: Schema-Aware Validation

\- M5: Proposed TP-SMIV



\## Evaluation Metrics



\- Integrity violation detection effectiveness

\- Precision, recall and F1-score where comparable

\- Validation latency

\- Throughput

\- Rule execution reduction

\- Scalability

\- Resource utilisation

\- Integrity enforcement correctness



\## Research Progress



\- \[x] Research topic identification

\- \[x] Baseline framework selection

\- \[x] Original JsonCurer execution

\- \[x] Preliminary integrity violation investigation

\- \[x] Initial synthetic dataset generation

\- \[x] Initial baseline benchmarking

\- \[ ] Complete baseline reproduction

\- \[ ] Native MongoDB implementation

\- \[ ] Proposed framework implementation

\- \[ ] Comparative experimental evaluation

\- \[ ] Final research analysis



\## Attribution



The original JsonCurer framework is attributable to its original authors. This repository documents our research group's reproduction experiments, proposed extensions and comparative evaluation.



\## Project Status



Research and development in progress. The proposed framework's effectiveness and performance improvements remain subject to experimental validation.

