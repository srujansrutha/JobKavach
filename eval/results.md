| model | n | json_valid_% | verdict_acc_% | macro_f1_% | scam_caught_% | legit_false_alarm_% | scam_type_acc_% |
|---|---|---|---|---|---|---|---|
| base_llama32_3b_ollama | 448 | 99.3 | 76.3 | 54.3 | 83.7 | 9.0 | 24.5 |
| base_qwen35_4b_ollama | 448 | 100.0 | 68.1 | 62.4 | 90.8 | 0.5 | 38.6 |

Verdict accuracy by test source (%)

| model | curated | emscad | synthetic_india |
|---|---|---|---|
| base_llama32_3b_ollama | 84.4 | 69.3 | 79.3 |
| base_qwen35_4b_ollama | 75.0 | 50.7 | 77.1 |
