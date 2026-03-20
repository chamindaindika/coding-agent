# AI Video Agent — Local Planner + Remote VGen Pipeline


This repository is a skeleton that demonstrates:
- Local LangChain planner / FastAPI for job intake
- Redis job queue (RQ) for background jobs
- A worker that calls a remote VGen-style rendering API
- Postprocessing: download, stitch using ffmpeg, basic verification
- Docker & docker-compose definitions for local dev


## Quickstart (local dev)
1. Install dependencies (see `requirements.txt`).
2. Start Redis.
3. `docker-compose up --build` (or run services individually).
4. POST to `http://localhost:8000/generate` with a JSON body.


See the `docs/` folder for API examples.
