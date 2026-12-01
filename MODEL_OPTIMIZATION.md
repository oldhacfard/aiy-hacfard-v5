# Model optimization and 50 GB installation budget

The ~50 GB target is an application + optional model budget, not a promise that one 50 GB model will run on every machine. The application foundation itself is small; model downloads are separate and should be opt-in.

## GGUF quantization choices (general guidance)
- **Q4_K_M:** smaller RAM/disk footprint; typically a reasonable starting point, but can lose accuracy compared with higher bitrates.
- **Q5_K_M:** larger footprint, often a quality/size middle ground.
- **Q6_K:** larger again, potentially better fidelity than lower-bit quantization; hardware limits may make it slower.
- **Mixed quantization:** selected tensors may use different precisions to balance quality and storage. Benefits depend on model and calibration.
- **KV cache:** lower precision KV cache may reduce memory at long context lengths, with possible quality implications.
- **CPU/GPU offload:** layer offload can improve latency if memory allows; partial offload and CPU fallback are hardware-dependent.

## Do not overpromise
Quantization cannot guarantee unchanged intelligence. Benchmark each model on the actual target device, document tokens/sec, prompt throughput, memory use, context configuration, and task results. Keep original model licensing and source metadata beside downloads.

## Runtime implementation status
The repository currently has provider-backed API chat, not a bundled GGUF runtime. llama.cpp integration, model downloading, hardware detection, load/unload UI, and benchmark automation are roadmap items—not implemented yet.
