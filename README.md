# GraphRAG Nexus

A production-grade Multimodal Retrieval-Augmented Generation system with Dynamic Knowledge Graphs.

## Architecture: Naive Vector RAG vs GraphRAG Nexus

```mermaid
graph TD
    subgraph Naive Vector RAG
        D1[Document] --> C1[Text Chunks]
        C1 --> E1[Vector Embedding]
        E1 --> V1[(Vector DB)]
        Q1[Query] --> QE1[Embed Query]
        QE1 -. similarity search .-> V1
        V1 --> A1[LLM Generation]
    end

    subgraph GraphRAG Nexus
        D2[Multimodal Document] --> C2[Chunks: Text, Image, Audio]
        C2 --> E2[Multimodal Embedding]
        E2 --> V2[(Qdrant Vector DB)]
        
        C2 --> EX[Entity & Relation Extractor]
        EX --> KG[(Neo4j Knowledge Graph)]
        KG -- Temporal Edges --> KG
        
        Q2[Multimodal Query] --> R1[Graph Traversal & Pruning]
        Q2 --> R2[Vector Search]
        
        R1 --> F1[Hybrid Fusion / Reciprocal Rank]
        R2 --> F1
        
        F1 --> A2[Answer Generator w/ Provenance]
        A2 --> HG[Hallucination Guard]
    end
```

## Setup & Running

1. **Environment:** Copy `.env.example` to `.env` and fill in keys if running in real mode.
2. **Docker Compose:** Run `docker-compose up -d` to start Neo4j, Qdrant, Postgres, and the API.
3. **Frontend:** Navigate to `graphrag_nexus/frontend`, run `npm install`, then `npm run dev`.

## Core Features
* **Graph-Native Architecture:** Neo4j is the primary source of truth, linked to vector chunks.
* **True Multimodal:** Processes Text, PDF, Images (CLIP), Audio (Whisper).
* **GraphRAG Communities:** Subgraph cluster detection using Leiden/Louvain algorithms.
* **Temporal Reasoning:** Tracks concept evolution via time-aware edges.
* **Source Provenance:** Every claim traces back to the specific chunk node.
