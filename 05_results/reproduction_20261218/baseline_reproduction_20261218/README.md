\# Repeated JsonCurer Baseline Experiments



\## 1. Experimental Objective



This experiment evaluates the processing performance of the original JsonCurer framework using controlled clean and corrupted synthetic JSON datasets.



\## 2. Experimental Configuration



\- Framework: JsonCurer

\- Upstream commit: ba735095e381b465df49e8616649c4c5f4d9f0e7

\- Dataset size: 1,000 records per dataset

\- Injected violations: 100 in the corrupted dataset

\- Dictionary similarity threshold: 0.5

\- Array similarity threshold: 0.5

\- Repetitions: 5 per dataset

\- Timing method: Python time.perf\_counter()

\- Statistical measures: Arithmetic mean and sample standard deviation

\- Execution method: Repeated execution within the same Python process, with fresh dataset loading before each repetition



\## 3. Experimental Results



| Metric | Clean Dataset | Corrupted Dataset |

|---|---:|---:|

| Mean schema generation time (ms) | 8427.26 | 7343.55 |

| SD schema generation time (ms) | 1425.35 | 486.20 |

| Mean issue detection time (ms) | 916.66 | 784.20 |

| SD issue detection time (ms) | 243.58 | 184.82 |

| Mean total processing time (ms) | 9343.92 | 8127.75 |

| SD total processing time (ms) | 1629.00 | 596.92 |

| Schema generation proportion (%) | 90.19 | 90.35 |



\## 4. Key Findings



Aggregated schema generation accounted for approximately 90% of the total processing time for both datasets.



The clean dataset exhibited greater processing time variability than the corrupted dataset. The corrupted dataset recorded a lower mean processing time under the tested configuration, although this observation does not establish a general causal relationship between data corruption and processing efficiency.



\## 5. Research Implications



The observed schema generation overhead motivates further investigation into reusable schema profiles and selective integrity validation mechanisms.



These findings support the design motivation of the proposed TP-SMIV framework but do not establish its effectiveness or performance advantage.



\## 6. Limitations



\- Only two datasets containing 1,000 records were evaluated.

\- Five repetitions were conducted for each dataset.

\- Repetitions were performed within the same Python process.

\- Warm-up, caching and background system workloads were not independently controlled.

\- Statistical significance has not been established.

\- The proposed framework has not yet been implemented or evaluated.

\- The measurements represent batch schema generation and issue detection rather than database write latency.



\## 7. Experimental Outputs



\- baseline\_all\_runs.csv: Individual timing measurements.

\- baseline\_summary.csv: Aggregated descriptive statistics.

\- clean\_1000\_run\_1.json to clean\_1000\_run\_5.json: Raw clean dataset results.

\- corrupted\_1000\_run\_1.json to corrupted\_1000\_run\_5.json: Raw corrupted dataset results.



\## 8. Reproduction



Execute the baseline script from the repository root using a Python environment containing the required JsonCurer dependencies:



`python 01\_baseline/run\_baseline.py`



Existing result files should be archived before rerunning the experiment because the script writes to the same output filenames.



Independent environment reproduction remains pending.

