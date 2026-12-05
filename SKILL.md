---
name: github-mcp-server
description: >
  Connect AI assistants directly to GitHub to discover repositories, inspect directory trees,
  safely read source code and dependency manifests, and conduct automated, evidence-backed
  Machine Learning portfolio evaluations. Use when exploring GitHub repositories, reviewing
  ML codebases, verifying architecture/framework claims, auditing technical projects, or
  preparing for technical interviews and portfolio presentations.
license: MIT
metadata:
  author: Hamna Ali
  version: "0.1.0"
  repository: "https://github.com/hamna-ali/GitHub-MCP-Server"
---

# GitHub MCP Server & ML Portfolio Analysis

An asynchronous Model Context Protocol (MCP) server engineered in Python 3.12 that equips AI assistants with 5 specialized tools to explore GitHub repositories, inspect directory hierarchies, read code safely, and perform evidence-based machine learning architecture evaluations.

---

## When to Use This Skill

Activate this skill whenever a user or agent workflow needs to:
- **Discover Repositories**: Search and list public or authenticated private repositories for any GitHub user or organization, filtering by keyword or programming language.
- **Inspect Repository Metadata**: Retrieve comprehensive repository details including description, default branch, topic tags, stars, forks, and licensing.
- **Explore Directory Trees**: Traverse complete repository trees recursively to map out project architecture, identifying source code, notebooks, configurations, and model artifacts.
- **Read & Decode Files Safely**: Retrieve file contents (e.g. `README.md`, `pyproject.toml`, `requirements.txt`, Dockerfiles, Python source) with built-in size caps and safe truncation.
- **Evaluate ML Projects with Evidence**: Automatically verify machine learning problem statements, frameworks, model architectures, datasets, training pipelines, evaluation metrics, and deployment approaches—strictly distinguishing documented facts from unverified claims.

---

## Available MCP Tools

This server exposes 5 core tools over standard JSON-RPC / stdio transport:

### 1. `list_repositories`
Discover and filter GitHub repositories accessible to the authenticated account or a specified user.
- **Parameters**:
  - `username` *(optional, string)*: Target GitHub username or organization (defaults to authenticated user).
  - `name_filter` *(optional, string)*: Filter repositories matching a substring in their name or description.
  - `language_filter` *(optional, string)*: Filter by primary programming language (e.g. `"Python"`, `"Jupyter Notebook"`).
  - `per_page` *(optional, integer, default 100)*: Items per page.
  - `max_pages` *(optional, integer, default 3)*: Pagination depth limit.
- **Returns**: Formatted summary text, repository list with stars/forks/visibility, and current GitHub API rate limit status.

### 2. `get_repository_details`
Retrieve comprehensive metadata and operational status for a specific repository.
- **Parameters**:
  - `owner` *(required, string)*: Repository owner (e.g. `"hamna-ali"`).
  - `repo` *(required, string)*: Repository name (e.g. `"Customer-Churn-Prediction"`).
- **Returns**: Full description, primary language, topic tags, license, clone URLs, open issue count, creation date, and last update timestamp.

### 3. `get_repository_tree`
Inspect the full directory structure and file tree of a repository.
- **Parameters**:
  - `owner` *(required, string)*: Repository owner.
  - `repo` *(required, string)*: Repository name.
  - `branch` *(optional, string)*: Target branch or commit SHA (defaults to default branch).
  - `recursive` *(optional, boolean, default true)*: Whether to traverse all subdirectories recursively.
- **Returns**: Total object count, array of tree items (`path`, `type`: `blob` or `tree`, `size` in bytes, `sha`), and truncation status.

### 4. `get_file_contents`
Read, decode, and inspect file contents safely.
- **Parameters**:
  - `owner` *(required, string)*: Repository owner.
  - `repo` *(required, string)*: Repository name.
  - `path` *(required, string)*: Relative path to the file (e.g. `"README.md"`, `"pyproject.toml"`).
  - `branch` *(optional, string)*: Target branch or commit SHA.
  - `max_size_bytes` *(optional, integer, default 500,000)*: Byte size threshold before safe truncation.
- **Returns**: Decoded UTF-8 content, byte size, file SHA, and truncation indicator.

### 5. `analyze_ml_repository`
Conduct an automated, structured machine learning portfolio review backed by concrete source evidence.
- **Parameters**:
  - `owner` *(required, string)*: Repository owner.
  - `repo` *(required, string)*: Repository name.
  - `branch` *(optional, string)*: Target branch or commit SHA.
- **Analyzes & Returns**:
  - **Problem Statement**: Domain, problem type (classification, regression, NLP, CV), business objective, and target variable.
  - **ML Frameworks**: Detected libraries (PyTorch, TensorFlow, XGBoost, Scikit-Learn, Hugging Face, etc.) categorized by role (Deep Learning, Tabular, MLOps, Serving).
  - **Model Architecture**: Base models, custom architectures, hyperparameters, and feature engineering.
  - **Datasets**: Data sources, preprocessing, splitting strategies, and data volume.
  - **Training Pipeline**: Loss functions, optimizers, learning rate schedules, and experiment tracking (MLflow, W&B).
  - **Evaluation**: Validation strategy, holdout metrics (ROC-AUC, PR-AUC, F1, Accuracy), and threshold calibration.
  - **Deployment**: Serving layer (FastAPI, Flask, Triton), containerization (Docker, Compose), and UI/dashboards (Streamlit, Gradio).
  - **Evidence Verification**: Cites exact filenames, sections, and lines where evidence was found; marks any undocumented aspect as unverified.

---

## Standard Multi-Step Workflow for AI Agents

When asked to evaluate or explore a GitHub repository or portfolio:

```mermaid
flowchart TD
    A["1. Discovery: list_repositories"] --> B["2. Metadata: get_repository_details"]
    B --> C["3. Architecture Map: get_repository_tree"]
    C --> D["4. Evidence Extraction: get_file_contents"]
    D --> E["5. ML Evaluation: analyze_ml_repository"]
    E --> F["6. Generate Evidence-Backed Assessment"]
```

1. **Discovery**: Call `list_repositories` to find relevant repositories, checking language, stars, and descriptions.
2. **Repository Deep-Dive**: Call `get_repository_details` to verify repository vitality, topics, license, and default branch.
3. **Directory Tree Mapping**: Call `get_repository_tree(recursive=True)` to identify main directories (`src/`, `notebooks/`, `artifacts/`, `configs/`, `tests/`).
4. **Targeted File Inspection**: Call `get_file_contents` to inspect documentation (`README.md`), configuration (`pyproject.toml`, `requirements.txt`), and source implementations.
5. **Automated ML Analysis**: Run `analyze_ml_repository` to obtain structured, evidence-cited evaluations across all 7 ML engineering dimensions.
6. **Synthesize Findings**: Present verified findings clearly citing source files and line references; separate verified facts from inferences or assumptions.

---

## Configuration & Environment Variables

| Variable | Required | Default | Description |
|:---|:---|:---|:---|
| `GITHUB_PERSONAL_ACCESS_TOKEN` | Recommended | None | GitHub Classic or Fine-grained Personal Access Token with read-only access to public or private repositories. |
| `GITHUB_API_URL` | Optional | `https://api.github.com` | GitHub API endpoint (supports GitHub Enterprise Server). |

> [!NOTE]
> When `GITHUB_PERSONAL_ACCESS_TOKEN` is provided, rate limits increase from 60 requests/hour (anonymous) to 5,000 requests/hour. Tokens are strictly masked and never echoed in logs or tool outputs.

---

## Security & Operational Guardrails

- **Read-Only Operations**: The server only performs read/inspection actions. It never commits code, creates issues, modifies settings, or mutates repository state.
- **Credential Protection**: Personal Access Tokens are loaded via secure Pydantic `SecretStr` models and scrubbed from error traces and JSON-RPC outputs.
- **Rate-Limit Awareness**: Tracks `x-ratelimit-remaining` and `x-ratelimit-reset` headers, proactively warning when quotas run low.
- **Oversized Blob Handling**: Files exceeding `max_size_bytes` (default 500 KB) are safely truncated with an explanatory notice to prevent context exhaustion.
