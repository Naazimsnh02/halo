"""Print sustained bf16 matmul TFLOPS over 20 s, then the GPU's temperature, SM clock and throttle reasons."""
import subprocess
import time

import torch

a = torch.randn(8192, 8192, device="cuda", dtype=torch.bfloat16)
torch.cuda.synchronize()
start, n = time.time(), 0
while time.time() - start < 20:
    a @ a
    n += 1
torch.cuda.synchronize()
print(round(n * 2 * 8192**3 / (time.time() - start) / 1e12))
print(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,clocks.sm,clocks_throttle_reasons.active",
                      "--format=csv,noheader"], capture_output=True, text=True).stdout.strip())
