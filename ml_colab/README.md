# ☁️ Google Colab (Training) Workspace

## Why this folder exists
This project **must** separate:
- **Training (Google Colab)**: heavy ML training + experiments (GPU)
- **Deployment (Local backend)**: stable inference + APIs

This folder contains **only training artifacts**:
- `notebooks/` : Colab notebooks (`.ipynb`)
- `data/`      : small, realistic datasets (or scripts to generate them)
- `models/`    : exported trained models (copied into backend at deploy time)

---

## Export rule (important)
Every training notebook must end by exporting:
- trained model file
- label mapping / config JSON
- any preprocessing config needed at inference time

Export location: `ml_colab/models/`

