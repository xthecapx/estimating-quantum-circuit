# Observed Cloud QPU & Error-Management Pricing (No Cost Prediction Models)

IBM USD figures use published Pay-As-You-Go ($96/RU = $1.60/QPU-s); Flex ($72/RU) and Premium ($48/RU) require annual commitments. Commercial middleware rows reflect public catalog/marketplace baselines as of 2026-12-04 (verify primary listings at submission).

| Platform | Hardware / Service | Billing Unit | Observed Jobs | Shots/Job | Observed Usage | Per-Job USD | 1,024-Shot USD | Cohort USD | Notes |
|---|---|---|---:|---:|---|---:|---:|---:|---|
| IBM Quantum | IBM Heron r2 (all RU-reported jobs) | Resource Unit (1 RU = 60 s QPU) | 2,277 | 1,024 | 75.964 RU (4557.8 s) | $3.15 | $3.15 | $7,292.55 | PAYG $96/RU (med 1.97s, max 2.83s); Flex $72/RU; Premium $48/RU |
| IBM Quantum | IBM Heron r2 (Shor N=15 w/ twirling+DD) | Resource Unit (1 RU = 60 s QPU) | 203 | 1,024 | 7.736 RU (464.2 s) | $3.36 | $3.36 | $742.64 | PAYG $96/RU (med 2.10s, max 2.83s); Flex $72/RU; Premium $48/RU |
| IBM Quantum | IBM Heron r2 (Grover 2–5q) | Resource Unit (1 RU = 60 s QPU) | 338 | 1,024 | 11.162 RU (669.7 s) | $3.16 | $3.16 | $1,071.53 | PAYG $96/RU (med 1.97s, max 2.03s); Flex $72/RU; Premium $48/RU |
| Amazon Braket | Rigetti Cepheus-1-108Q | $0.30/task + $0.000425/shot | 216 | 1,024 | 221,184 shots | $0.74 | $0.74 | $158.80 | 10k shots = $4.55/task |
| Amazon Braket | IonQ Forte-1 (exploratory) | $0.30/task + $0.080000/shot | 10 | 100 | 1,000 shots | $8.30 | $82.22 | $83.00 | 2.5k-shot mitigation floor = $200.30; 10k shots = $800.30 |
| IBM Quantum Catalog | Qiskit Functions (incl. Qedma QESEM) | Enterprise plan + RUs (quantum + classical) | — | — | Gated (Flex / Premium) | — | — | — | Requires Flex ($28.8k/yr floor) or Premium ($249.6k/yr floor); mitigation adds QPU-time multipliers |
| Q-CTRL (AWS / IBM) | Fire Opal / Performance Management | SaaS subscription + underlying QPU fees | — | — | Commercial SaaS / Function | — | — | — | AWS Marketplace tier starts ~$5,000/mo ($60k/yr) plus QPU runtime; error suppression only (not QEC) |
