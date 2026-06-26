# Neo4j + LlamaIndex Property Graph Boilerplate

This repository contains a production-grade context graph prototype boilerplate utilizing **Neo4j** and **LlamaIndex Property Graph**. 

It provides modular structures for document parsing, graph extraction (supporting both schema-free and schema-enforced models), multiple context retrieval modes (semantic vectors, LLM synonyms, Text-to-Cypher translations, and combined hybrid modes), a robust CLI, and an interactive Streamlit UI dashboard.

---

## Features

- **Modular Backend Architecture**: Separate config, database connection, extractor definitions, ingestion pipelines, and retrieval services under the `src/` directory.
- **Multiple Graph Extractor Modes**:
  - `implicit`: Default schema-free extraction combining contextual sentence paths.
  - `simple`: Flexible LLM-generated triplets.
  - `schema`: Strict, predefined entity classes (`PERSON`, `ORGANIZATION`, `PROJECT`, `TECHNOLOGY`, `ROLE`, `EVENT`) and relationship rules.
- **Advanced Graph Retrievers**:
  - `vector`: Semantic vector matching over graph nodes.
  - `synonym`: LLM keyword and synonym expansion.
  - `cypher`: Text-to-Cypher query generation and structured database resolution.
  - `hybrid`: Combines vector similarity and synonym matches for holistic RAG traversal.
- **Interactive Streamlit UI**: Visualize synthesized LLM answers, retrieved path metadata, generated Cypher scripts, and raw source text chunks.
- **Developer Command Line Interface (CLI)**: Perform connectivity testing, document ingestion, and queries from the terminal.

---

## Prerequisites

1. **Python 3.10+**
2. **Neo4j Instance**:
   - *Local (Docker)*: Run the following command to launch a local Neo4j instance:
     ```bash
     docker run \
       -d \
       --name neo4j \
       -p 7474:7474 -p 7687:7687 \
       -e NEO4J_AUTH=neo4j/password \
       -e NEO4J_PLUGINS='["apoc"]' \
       -e "NEO4J_dbms_security_procedures_unrestricted=apoc.*" \
       neo4j:latest
     ```
     Once started, you can access the Neo4j Browser dashboard at `http://localhost:7474` (username: `neo4j`, password: `password`).
   - *Cloud (Neo4j Aura)*: Create a free database instance on [Neo4j Aura](https://neo4j.com/cloud/platform/aura-graph-database/).
3. **OpenAI API Key**: Required for graph extraction and vector embeddings.

---

## Getting Started

### 1. Installation

Install all required Python libraries:

```bash
pip install -r requirements.txt
```

### 2. Environment Setup

Copy the example environment file and configure your credentials:

```bash
cp .env.example .env
```

Open `.env` and fill in the configuration details:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
NEO4J_DATABASE=neo4j

OPENAI_API_KEY=your_actual_openai_api_key_here
```

### 3. Connection Diagnostics

Validate that your Neo4j instance is running and reachable using the CLI diagnostic tool:

```bash
python main.py check-connection
```

---

## Usage Guide

### Ingestion

Ingest the provided sample corporate narrative into Neo4j:

```bash
python main.py ingest --file data/sample_context.txt --mode schema
```
*Options for `--mode` include `implicit`, `simple`, or `schema`.*

### Querying via CLI

Query the ingested context graph from your terminal:

```bash
python main.py query "Who reports to Sarah Chen and what projects does Sarah manage?" --mode hybrid
```
*Options for `--mode` include `hybrid`, `vector`, `synonym`, or `cypher`.*

### Web Dashboard

To launch the premium Streamlit web UI and interact with your graph:

```bash
streamlit run app.py
```

Open your browser and navigate to the local address displayed (typically `http://localhost:8501`).

---

## Codebase Architecture

```
.
├── README.md                      # Setup and usage guide
├── requirements.txt               # Project dependencies
├── .env.example                   # Environment configuration template
├── .env                           # Local environment variables
├── main.py                        # CLI entrypoint
├── app.py                         # Streamlit dashboard
├── data/
│   └── sample_context.txt         # Fictional corporate narrative context data
└── src/
    ├── __init__.py
    ├── config.py                  # Environment loader and LlamaIndex model configurations
    ├── connection.py              # Neo4j connections and Graph Store helpers
    ├── extractor.py               # Custom Schema and Implicit Graph Extractor configurations
    ├── ingest.py                  # Ingestion pipelines for parsing and saving graph structures
    └── query.py                   # Custom Graph Retrievers and Q&A engine
```
