@echo off
REM Separate GPU environment for local evaluation (does not touch any other venv).
cd /d %~dp0..\..
uv venv .venv-gpu --python 3.12 > JobKavach\eval\setup_gpu_env.log 2>&1
uv pip install --python .venv-gpu\Scripts\python.exe torch --index-url https://download.pytorch.org/whl/cu130 >> JobKavach\eval\setup_gpu_env.log 2>&1
uv pip install --python .venv-gpu\Scripts\python.exe transformers peft accelerate bitsandbytes pandas requests >> JobKavach\eval\setup_gpu_env.log 2>&1
.venv-gpu\Scripts\python.exe -c "import torch, transformers, peft; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), 'transformers', transformers.__version__, 'peft', peft.__version__)" >> JobKavach\eval\setup_gpu_env.log 2>&1
echo done > JobKavach\eval\setup_gpu_env.done
