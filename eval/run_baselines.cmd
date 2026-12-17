@echo off
REM Runs the local Ollama baselines one after another (resumes if partly done).
cd /d %~dp0..
set PYTHONIOENCODING=utf-8
..\.venv\Scripts\python.exe -u eval\run_eval.py --backend ollama --model llama3.2:3b --name base_llama32_3b_ollama > eval\baseline_llama.log 2>&1
..\.venv\Scripts\python.exe -u eval\run_eval.py --backend ollama --model qwen3.5:4b --name base_qwen35_4b_ollama > eval\baseline_qwen.log 2>&1
echo done > eval\baselines.done
