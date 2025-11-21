# Aurora Graph (LangGraph + AWS Bedrock)

Aurora is a LangGraph workflow that lets Solarity teammates access operational data via natural language inside a secure, first-party platform. The graph routes each request to specialized nodes (permissions, history answers, document analysis, SQL subgraph, HR roster lookup, and general LLM responses). It uses AWS Bedrock models, a MySQL database client, and is packaged in Docker to run as an AWS Lambda container. Raw interaction state can be stored in S3 object storage (data lake pattern) for later analysis/audit.

## Capabilities
- Self-service data access: Natural-language questions to the Solarity DB through a dedicated DB agent (SQL-generating subgraph + `solarityDB` client library).
- Permission and safety gating: Consent collection/verification before serving answers.
- Smart routing: Chooses DB, HR roster, history-only answer, document analysis, or general LLM reply depending on the intent/context.
- Multi-model support: Works with multiple Bedrock models (Claude/Nova) and is easy to extend.
- Document analysis: Accepts S3 links and uses Bedrock for multi-document reasoning.
- Data lake logging concept: Raw graph states/checkpoints can be kept in S3 (object storage) for downstream analytics and lineage.

## Graph at a glance
- Entry: `app.py` builds the graph and feeds user input (Lambda-compatible handler).
- Nodes:
  - Permissions flow: present/review policies; accept/reject.
  - Input/history: load prior Q&A context.
  - Router: picks the next node based on the user request.
  - DB agent (subgraph): generates and executes SQL via `toolchain/nodos_sqlAgent.py` and the in-house `solarityDB` library (`solarityDB/database.py`).
  - HR roster node: answers from the HR CSV.
  - Document analysis node: consumes S3 URIs and calls Bedrock.
  - Regular/general node: uses the selected Bedrock LLM for non-DB tasks.
  - History answer node: responds using prior stored Q&A.
- Checkpointing/logging: designed to push raw state to S3 (object storage) to act as a lightweight data lake for future analysis.

## Project structure
- `app.py`: Lambda entrypoint; builds and runs the main graph.
- `cli.py`: Minimal local runner for quick testing.
- `toolchain/`: Graph definition (`nodos_grafo.py`), SQL subgraph (`nodos_sqlAgent.py`), model config, and helpers.
- `solarityDB/`: Thin MySQL client used by the DB node.
- `cw_logging/`: Lightweight logger.
- `utils/`: Prompt templates (in production fetched from S3).
- `files/`: **Not committed data placeholders.** See `files/README.md` for required local assets (HR CSV, DB schemas, routing JSONs).
- `Dockerfile` + `deploy.sh`: Build/push image for AWS Lambda.
- `.env.example`: Template for required environment variables.

## Setup
1) Create and activate a virtual env:
```bash
python -m venv env
env\Scripts\activate
```
2) Install dependencies:
```bash
pip install -r requirements.txt
```
3) Copy `.env.example` to `.env` and fill:
- MySQL: `DATABASE_DATABASE`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT`
- AWS: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION=us-east-1`
4) Add the required data files to `files/` as described in `files/README.md`.

## Run locally
- Quick console test: `python cli.py`
- Lambda-compatible container: `docker build -t ia-solarity .`

## Deployment (Lambda container)
- Build the image locally, authenticate to ECR, tag, push, and point the Lambda function to the new image. See `deploy.sh` for the exact commands.
