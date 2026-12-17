"""Download Qwen/Qwen3.5-4B into the local Hugging Face cache for local evaluation."""
import time

from huggingface_hub import snapshot_download

t = time.time()
path = snapshot_download("Qwen/Qwen3.5-4B", allow_patterns=["*.json", "*.safetensors", "*.jinja", "*.txt", "*.model"])
print(f"downloaded to {path} in {time.time() - t:.0f}s", flush=True)
