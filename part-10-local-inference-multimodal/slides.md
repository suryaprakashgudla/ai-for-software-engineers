# Part 10: Local Inference & Multimodal AI

> Optional extension module: Hardware constraints, serving mechanics, and non-text inputs.

* **Quantization (FP16 -> INT8/INT4):** Shrinks VRAM footprint and memory-bandwidth pressure with modest accuracy trade-offs—always benchmark on your task evals.
* **KV cache & batching:** Attention caches grow with sequence length and concurrency; continuous batching and paged memory keep throughput high.
* **Multimodal pipelines:** Normalize images/PDFs/audio into clean intermediate artifacts (OCR/layout extraction, timestamps) before indexing or reasoning.
* **Deployment split:** Keep sensitive or offline workloads local/VPC; burst to managed APIs for peak or frontier reasoning.
