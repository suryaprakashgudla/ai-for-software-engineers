# Part 9: Adaptation (Fine-Tuning, LoRA & Distillation)

> Optional extension module: When prompting and RAG are not enough.

* **Supervised Fine-Tuning (SFT):** Adapts behavior/format on curated input-output pairs.
* **LoRA / QLoRA:** Trains small low-rank adapter weights while keeping base weights mostly frozen—cheaper storage and swap-in per task.
* **Distillation:** Uses a strong teacher model's trajectories to generate training data for a faster, cheaper student model.
* **Caveat:** Data curation and label quality matter far more than adapter rank; re-verify after every base-model upgrade.
