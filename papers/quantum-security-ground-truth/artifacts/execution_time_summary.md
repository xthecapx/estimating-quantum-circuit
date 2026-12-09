# Execution Time and Shot Summary (2,919 Completed Jobs)

Four disjoint cohorts covering all 2,919 completed jobs (2,693 IBM Heron r2 and 226 Amazon Braket). Commercial pricing is outside scope; all quantities are physical execution times, job timestamps, and shot counts from frozen exports.

| Cohort | Jobs | Shots/job | Total shots | Total reported QPU usage | Median reported QPU usage | Median circuit execution | Median active job runtime | Median submission-to-completion time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IBM Heron r2, RU records | 2,289 | 1,024 | 2,343,936 | 4,582.0 s | 1.972 s | 0.270 s | 4.92 s | Not summarized |
| IBM Fez, older whole-second records | 404 | 1,024 | 413,696 | 816 whole s | 2 whole s | Not isolated | 4.62 s | Not summarized |
| Rigetti Cepheus-1-108Q, Braket | 216 | 1,024 | 221,184 | Not isolated | Not isolated | Not isolated | Not isolated | 209.2 s |
| IonQ Forte-1, Braket, exploratory | 10 | 100 | 1,000 | Not isolated | Not isolated | Not isolated | Not isolated | 433.0 s |

Notes: IBM reported QPU usage equals `g.cost_rus * 60` for the 2,289 RU-logged jobs and `g.quantum_seconds` for the 404 older `ibm_fez` jobs. Active job runtime is `g.run_seconds` (running to finished). Median IBM queue wait (`g.queue_seconds`, created to running) is 526.4 s across all 2,693 IBM jobs. Braket submission-to-completion time (`g.finished_at - g.submitted_at` in UTC) combines queueing, compilation, and execution.
