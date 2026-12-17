| model | n | json_valid_% | verdict_acc_% | macro_f1_% | scam_caught_% | legit_false_alarm_% | legit_flagged_% | scam_type_acc_% |
|---|---|---|---|---|---|---|---|---|
| kaggle_base | 448 | 100.0 | 66.5 | 60.3 | 90.2 | 1.9 | 39.5 | 40.8 |
| kaggle_run1 | 448 | 100.0 | 89.3 | 87.1 | 92.9 | 4.3 | 7.1 | 72.8 |
| kaggle_v2_base | 448 | 100.0 | 66.5 | 60.3 | 90.2 | 1.9 | 39.5 | 40.8 |
| kaggle_v2_jobkavach_hf | 448 | 100.0 | 89.3 | 87.1 | 92.9 | 4.3 | 7.1 | 72.8 |

Verdict accuracy by test source (%)

| model | curated | emscad | synthetic_india |
|---|---|---|---|
| kaggle_base | 81.2 | 51.3 | 73.3 |
| kaggle_run1 | 78.1 | 87.3 | 91.7 |
| kaggle_v2_base | 81.2 | 51.3 | 73.3 |
| kaggle_v2_jobkavach_hf | 78.1 | 87.3 | 91.7 |
