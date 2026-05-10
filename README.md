# Indic Chat Firewall (Edge MoE Microservice)

This repository contains a high-throughput, memory-efficient content moderation microservice designed to run on Apple Silicon. It utilizes a quantized local inference engine to classify Hindi and Hinglish text as "safe" or "toxic" in real-time.

## Architecture

This project splits the architecture into two distinct layers to maximize hardware efficiency and security:

1. **The Inference Engine (`llama.cpp`)**: A C++ engine utilizing Apple's Metal Performance Shaders (MPS) to offload calculations to the GPU. It enforces a strict **GBNF Grammar constraint** to mathematically guarantee 100% valid JSON output.
2. **The FastAPI Gateway (`main.py`)**: A lightweight, asynchronous Python API acting as the entry point. It utilizes Pydantic schemas to validate incoming payloads and manages connection pooling (`httpx.AsyncClient`) to communicate with the C++ engine.

## Features

- **Continuous Batching**: Configured to process up to 4 concurrent user requests in the exact same millisecond via `llama-server`.
- **KV Cache Optimization (Prompt Caching)**: Eliminates system prompt recalculation via the `--kv-unified` flag, shaving hundreds of milliseconds off sequential requests.
- **Strict Format Adherence**: Zero JSON parsing errors thanks to grammar-level logit processing.

## Setup & Running Locally

### 1. Download the Weights
Ensure you have the `sarvamai/sarvam-2b-v0.5` model in GGUF format located in a `models/` directory.

### 2. Start the Inference Engine
```bash
llama-server \
  --model ./models/sarvam-2b-v0.5.Q8_0.gguf \
  --n-gpu-layers 99 \
  --ctx-size 2048 \
  --host 127.0.0.1 \
  --port 8081 \
  --parallel 4 \
  --temp 0.0 \
  --grammar-file ./moderation_grammar.gbnf \
  --kv-unified
```

### 3. Start the FastAPI Gateway
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r gateway/requirements.txt
uvicorn gateway.main:app --port 8080
```

### 4. Test the API
You can hit the API via `curl` or use the interactive Swagger UI at `http://127.0.0.1:8080/docs`.

```bash
curl -X POST http://127.0.0.1:8080/moderate \
  -H "Content-Type: application/json" \
  -d '{"text": "sab chutiye hain, mat khelo", "language": "hi-en"}'
```

## Benchmarking
Run the included stress test to simulate concurrent traffic:
```bash
python benchmark/stress_test.py
```
