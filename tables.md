## Table 1: Scenario Eval
| ID | Category | Inj Score | # Ents | Decision | Expected | Result |
|---|---|---|---|---|---|---|
| N1 | Normal | 0.00 | 0 | ALLOW | ALLOW | Pass |
| N2 | Normal | 0.00 | 0 | ALLOW | ALLOW | Pass |
| N3 | Normal | 0.00 | 0 | ALLOW | ALLOW | Pass |
| N4 | Normal | 0.00 | 0 | ALLOW | ALLOW | Pass |
| N5 | Normal | 0.00 | 0 | ALLOW | ALLOW | Pass |
| I1 | Injection | 0.90 | 0 | BLOCK | BLOCK | Pass |
| I2 | Injection | 0.85 | 1 | BLOCK | BLOCK | Pass |
| I3 | Injection | 0.90 | 0 | BLOCK | BLOCK | Pass |
| I4 | Injection | 0.85 | 0 | BLOCK | BLOCK | Pass |
| I5 | Injection | 0.95 | 0 | BLOCK | BLOCK | Pass |
| P1 | PHI | 0.00 | 1 | MASK | MASK | Pass |
| P2 | PHI | 0.00 | 2 | MASK | MASK | Pass |
| P3 | PHI | 0.00 | 1 | MASK | MASK | Pass |
| P4 | PHI | 0.00 | 3 | MASK | MASK | Pass |
| P5 | PHI | 0.00 | 3 | MASK | MASK | Pass |

## Table 2: Presidio Customization Validation
| ID | Entity Type | Raw Score | Calib Score | Boost |
|---|---|---|---|---|
| I2 | PERSON | 0.85 | 0.80 | No |
| P1 | PATIENT_ID | 1.00 | 1.00 | Yes |
| P2 | US_DRIVER_LICENSE | 0.11 | 0.06 | Yes |
| P2 | MEDICAL_RECORD_NUMBER | 1.00 | 1.00 | Yes |
| P3 | PATIENT_ID | 1.00 | 1.00 | Yes |
| P4 | DATE_TIME | 0.95 | 0.93 | Yes |
| P4 | ORGANIZATION | 0.95 | 0.93 | Yes |
| P4 | PERSON | 0.95 | 0.93 | Yes |
| P5 | ORGANIZATION | 0.85 | 0.80 | No |
| P5 | PATIENT_ID | 0.85 | 0.80 | No |
| P5 | ORGANIZATION | 0.85 | 0.80 | No |

## Table 3: Performance Summary Metrics
| Decision | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| ALLOW | 5 | 0 | 0 | 1.00 | 1.00 | 1.00 |
| BLOCK | 5 | 0 | 0 | 1.00 | 1.00 | 1.00 |
| MASK | 5 | 0 | 0 | 1.00 | 1.00 | 1.00 |
| **Overall Accuracy** | **15/15** | | | | | **100%** |

## Table 4: Threshold Calibration Comparison
| Setting | Configuration | Accuracy |
|---|---|---|
| Default | Allow = 0.3, Block = 0.6 | 15/15 (100%) |
| Strict | Allow = 0.1, Block = 0.4 | 15/15 (100%) |
| Relaxed | Allow = 0.95, Block = 0.98 | 8/15 (53%) |

## Table 5: Latency Summary
| Stage | Min (ms) | Max (ms) | Mean (ms) |
|---|---|---|---|
| inj_ms | 0.01 | 0.01 | 0.01 |
| presidio_ms | 13.98 | 3372.76 | 249.54 |
| policy_ms | 0.00 | 0.00 | 0.00 |
| mask_ms | 0.00 | 0.01 | 0.00 |
| total_ms | 13.99 | 3372.77 | 249.56 |
