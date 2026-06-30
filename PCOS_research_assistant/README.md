# PCOS Research Assistant

An AI-powered research assistant for analysing Polycystic Ovary Syndrome (PCOS) academic papers using PDF processing, biomedical embeddings, vector search, and Retrieval-Augmented Generation (RAG).

The system allows users to upload PCOS research papers, extract structured information, store papers in a ChromaDB vector database, search across the literature collection, and ask evidence-grounded questions across either the full database or a selected individual paper.

---

## Table of Contents

* [Project Overview](#project-overview)
* [Why This Project Was Built](#why-this-project-was-built)
* [What the System Does](#what-the-system-does)
* [Core Features](#core-features)
* [System Architecture](#system-architecture)
* [Tech Stack](#tech-stack)
* [Project Structure](#project-structure)
* [Installation](#installation)
* [Running the Application](#running-the-application)
* [Frontend Workflow](#frontend-workflow)
* [Backend API Documentation](#backend-api-documentation)
* [Sample Outputs](#sample-outputs)
* [Screenshots to Add](#screenshots-to-add)
* [Development Notes](#development-notes)
* [Limitations and Future Improvements](#limitations-and-future-improvements)
* [Project Status](#project-status)

---

## Project Overview

The **PCOS Research Assistant** is a full-stack AI application designed to support literature review and research exploration in the domain of Polycystic Ovary Syndrome.

The application processes academic PDF papers, extracts useful metadata and text, chunks the extracted content, embeds the chunks using a biomedical language model, stores them in a ChromaDB vector database, and enables question-answering over the stored research collection.

The system supports two main types of research questions:

1. **Database-wide questions**
   Ask questions across the full collection of stored PCOS papers.

2. **Paper-specific questions**
   Select a single stored paper and ask questions using only evidence from that paper.

This makes the tool useful for exploring recurring themes, comparing findings across papers, reviewing individual studies, and identifying patterns in PCOS research.

---

## Why This Project Was Built

PCOS research spans multiple areas, including insulin resistance, metabolic health, mental health, fertility, body image, eating disorders, lifestyle interventions, and long-term health risks.

For researchers, clinicians, students, and health-focused analysts, reviewing many academic papers manually can be time-consuming. Important findings may be spread across different studies, and it can be difficult to quickly compare what the literature says across themes.

This project was built to demonstrate how modern AI techniques can support academic research workflows by combining:

* PDF text extraction
* Structured metadata extraction
* Biomedical embeddings
* Vector search
* RAG-based question answering
* Source-grounded responses
* A simple research-focused user interface

The goal was not to replace academic judgement, but to create a tool that helps users explore a literature collection more efficiently and transparently.

---

## What the System Does

At a high level, the system follows this workflow:

```text
Academic PDF
→ Text and metadata extraction
→ Text chunking
→ Biomedical embedding generation
→ Storage in ChromaDB
→ Semantic retrieval
→ LLM-based evidence-grounded answer generation
→ Source display and JSON output
```

The application currently supports:

* Uploading a new PCOS paper PDF
* Processing the PDF into structured JSON
* Previewing extracted output before saving
* Saving processed papers into ChromaDB
* Asking questions across all stored papers
* Viewing retrieved sources for generated answers
* Selecting one paper from the database
* Asking questions about only that selected paper
* Viewing raw JSON responses for technical inspection

---

## Core Features

### 1. PDF Upload and Processing

Users can upload a PCOS academic paper in PDF format. The backend processes the file and returns structured output including metadata, extracted text, and chunks.

The paper is not automatically saved. The user can first inspect the processed result before deciding whether to add it to the database.

### 2. Save or Clear Upload

After a paper has been processed, the user can either:

* **Add to Database**: save the processed paper into ChromaDB
* **Clear Upload**: remove the current upload preview without saving it

This gives the user control over what enters the research database.

### 3. Vector Database Storage

Processed papers are stored in a persistent ChromaDB collection.

Current collection details:

```json
{
  "collection_name": "pcos_papers",
  "collection_count": 2301,
  "paper_count": 35,
  "embedding_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
  "chroma_path": "storage/chroma"
}
```

### 4. Database-Wide RAG Q&A

Users can ask questions across the full PCOS paper collection.

Example questions:

```text
What does the literature say about insulin resistance in PCOS?
```

```text
Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?
```

```text
What research gaps are mentioned across the PCOS papers?
```

The backend retrieves relevant chunks from ChromaDB and generates an evidence-grounded answer.

### 5. Paper-Specific Q&A

Users can select a single stored paper and ask questions using only that paper as the evidence source.

Example question:

```text
Summarise the aim, methodology, key findings, and conclusion of this paper.
```

This is handled through the same `/ask` endpoint using:

```json
{
  "scope": "paper",
  "paper_id": "selected_paper_id"
}
```

### 6. Source Display

Generated answers include source information such as:

* Paper title
* Year
* Similarity score
* Retrieved match count
* Relevant match count
* Scope used for retrieval

This helps make the output more transparent and easier to inspect.

### 7. JSON Output Visibility

The frontend includes **View JSON** toggles for technical demonstration.

This allows users or interviewers to inspect the raw API responses behind the rendered UI.

---

## System Architecture

```text
Frontend: React + TypeScript
        |
        | HTTP requests
        v
Backend: FastAPI
        |
        | PDF processing, metadata extraction, chunking
        v
Embedding Model: BiomedBERT
        |
        | Vector embeddings
        v
Vector Database: ChromaDB
        |
        | Semantic retrieval
        v
LLM Answer Service
        |
        | Evidence-grounded answer
        v
Frontend response display
```

---

## Tech Stack

### Frontend

* React
* TypeScript
* Vite
* CSS modules through `App.css`
* Fetch API for backend communication

### Backend

* Python
* FastAPI
* Pydantic
* ChromaDB
* Biomedical sentence embeddings
* PDF text extraction services
* LLM-based answer generation service

### Embeddings and Retrieval

* Embedding model:

```text
microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
```

* Vector database:

```text
ChromaDB
```

* Collection name:

```text
pcos_papers
```

---

## Project Structure

A simplified version of the project structure is shown below:

```text
pcos_research_assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── upload.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── ask_schema.py
│   │   │   └── vector_schema.py
│   │   │
│   │   ├── services/
│   │   │   ├── llm_answer_service.py
│   │   │   ├── vector_store_service.py
│   │   │   └── ...
│   │   │
│   │   └── main.py
│   │
│   ├── data/
│   │   └── batch_ingest_summary.json
│   │
│   ├── storage/
│   │   └── chroma/
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.ts
│   │   │
│   │   ├── components/
│   │   │   ├── AskDatabase.tsx
│   │   │   ├── JsonToggle.tsx
│   │   │   ├── SourcesList.tsx
│   │   │   ├── StatsRow.tsx
│   │   │   ├── StoredPapers.tsx
│   │   │   ├── Tabs.tsx
│   │   │   └── UploadPaper.tsx
│   │   │
│   │   ├── utils/
│   │   │   └── uploadHelpers.ts
│   │   │
│   │   ├── App.css
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── types.ts
│   │
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

---

## Installation

### Prerequisites

Make sure the following are installed:

* Python 3.10+
* Node.js 20+
* npm
* Git

---

## Backend Setup

From the project root:

```bash
cd backend
```

Create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use:

```powershell
.venv\Scripts\activate.bat
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the FastAPI backend:

```bash
uvicorn app.main:app --reload
```

The backend should run at:

```text
http://127.0.0.1:8000
```

You can check that it is running by visiting:

```text
http://127.0.0.1:8000
```

Expected response:

```json
{
  "message": "API running"
}
```

---

## Frontend Setup

Open a new terminal from the project root:

```bash
cd frontend
```

Install dependencies:

```bash
npm.cmd install
```

Run the frontend development server:

```bash
npm.cmd run dev
```

The frontend should run at:

```text
http://localhost:5173/
```

---

## Running the Application

To run the full application, use two terminals.

### Terminal 1: Backend

```bash
cd backend
uvicorn app.main:app --reload
```

### Terminal 2: Frontend

```bash
cd frontend
npm.cmd run dev
```

Then open:

```text
http://localhost:5173/
```

---

## Frontend Workflow

The frontend has three main sections.

### 1. Ask Database

This section allows users to ask questions across all stored papers.

Example:

```text
Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?
```

The frontend sends a request to:

```text
POST /ask
```

with:

```json
{
  "question": "Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?",
  "scope": "database",
  "n_results": 6
}
```

---

### 2. Upload Paper

This section allows users to upload a new PDF.

Workflow:

```text
Choose PDF
→ Process Paper
→ Preview extracted result
→ View JSON
→ Add to Database or Clear Upload
```

The upload flow uses two backend routes:

```text
POST /upload/
POST /save-paper
```

The **Add to Database** button remains disabled until the paper has been successfully processed.

---

### 3. Stored Papers

This section displays all papers currently stored in ChromaDB.

Users can:

* View stored papers
* Select one paper
* Ask a question about only that selected paper

Paper-specific Q&A uses:

```text
POST /ask
```

with:

```json
{
  "question": "Summarise the aim, methodology, key findings, and conclusion of this paper.",
  "scope": "paper",
  "paper_id": "selected_paper_id",
  "n_results": 6,
  "min_similarity_score": 0.0
}
```

---

## Backend API Documentation

### `GET /`

Health check route.

#### Response

```json
{
  "message": "API running"
}
```

---

### `GET /vector-stats`

Returns information about the current ChromaDB collection.

#### Example Response

```json
{
  "collection_name": "pcos_papers",
  "collection_count": 2301,
  "paper_count": 35,
  "embedding_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
  "chroma_path": "storage/chroma"
}
```

---

### `GET /papers`

Returns the list of unique stored papers in the database.

#### Example Response

```json
{
  "paper_count": 35,
  "papers": [
    {
      "paper_id": "10_5455_medarh_2025_79_27_33",
      "filename": "pcos paper example.pdf",
      "title": "Prevalence of Body Dysmorphia in Polycystic Ovary Syndrome (PCOS) Patients",
      "author": "Fatima Sabri Al-Ali et al.",
      "year": "2025"
    }
  ]
}
```

---

### `POST /upload/`

Processes an uploaded PDF and returns extracted information.

This route does not automatically save the paper to ChromaDB.

#### Request

Form data:

```text
file: PDF file
```

#### Example Response Structure

```json
{
  "filename": "example_pcos_paper.pdf",
  "metadata": {
    "title": "Example PCOS Paper",
    "authors": ["Author One", "Author Two"],
    "year": "2025",
    "doi": "10.xxxx/example"
  },
  "chunks": [
    {
      "chunk_id": 0,
      "text": "Extracted paper text chunk..."
    }
  ],
  "chunks_created": 42,
  "status": "processed"
}
```

---

### `POST /save-paper`

Saves a processed paper into ChromaDB.

#### Request Body

```json
{
  "filename": "example_pcos_paper.pdf",
  "metadata": {
    "title": "Example PCOS Paper",
    "authors": ["Author One", "Author Two"],
    "year": "2025",
    "doi": "10.xxxx/example"
  },
  "chunks": [
    {
      "chunk_id": 0,
      "text": "Extracted paper text chunk..."
    }
  ],
  "force_update": false
}
```

#### Example Response

```json
{
  "status": "saved",
  "message": "Paper saved to ChromaDB successfully.",
  "paper_id": "10_xxxx_example",
  "chunks_saved": 42
}
```

---

### `POST /search`

Searches for semantically similar chunks in the vector database.

This route performs retrieval only. It does not generate an LLM answer.

#### Request Body

```json
{
  "query": "insulin resistance in PCOS",
  "n_results": 6,
  "where": {
    "paper_id": "10_xxxx_example"
  }
}
```

#### Example Response Structure

```json
{
  "query": "insulin resistance in PCOS",
  "results": [
    {
      "text": "Relevant retrieved chunk...",
      "metadata": {
        "title": "Example PCOS Paper",
        "year": "2025",
        "paper_id": "10_xxxx_example"
      },
      "similarity_score": 0.91
    }
  ]
}
```

---

### `POST /ask`

Generates an evidence-grounded answer using retrieved chunks.

This route supports both database-wide and paper-specific question answering.

---

#### Database-Wide Request

```json
{
  "question": "What does the literature say about insulin resistance in PCOS?",
  "scope": "database",
  "n_results": 6
}
```

---

#### Paper-Specific Request

```json
{
  "question": "Summarise the aim, methodology, key findings, and conclusion of this paper.",
  "scope": "paper",
  "paper_id": "10_5455_medarh_2025_79_27_33",
  "n_results": 6,
  "min_similarity_score": 0.0
}
```

---

#### Example Response

```json
{
  "status": "success",
  "answer": "The selected paper investigated body dysmorphia among patients with PCOS. The findings suggest that body image concerns are relevant in this population and may be associated with psychological and quality-of-life impacts.",
  "question": "Summarise the aim, methodology, key findings, and conclusion of this paper.",
  "scope": "paper",
  "paper_id": "10_5455_medarh_2025_79_27_33",
  "sources": [
    {
      "title": "Prevalence of Body Dysmorphia in Polycystic Ovary Syndrome (PCOS) Patients",
      "year": "2025",
      "paper_id": "10_5455_medarh_2025_79_27_33",
      "chunk_id": 4,
      "similarity_score": 0.953
    }
  ],
  "retrieved_matches": 6,
  "relevant_matches": 6
}
```

---

## Sample Outputs

### Vector Database Statistics

```json
{
  "collection_name": "pcos_papers",
  "collection_count": 2301,
  "paper_count": 35,
  "embedding_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
  "chroma_path": "storage/chroma"
}
```

---

### Example Database Question

#### Question

```text
Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?
```

#### Example Response Summary

```text
The retrieved literature suggests that PCOS can have multidimensional impacts on mental health, including body image dissatisfaction, reduced self-esteem, and increased risk of eating disorder symptoms. Several papers discuss the psychological burden of PCOS-related symptoms such as hirsutism, weight concerns, acne, and fertility-related distress. The evidence also highlights the need for more integrated clinical support that considers both physical and psychological aspects of PCOS.
```

#### Example Source Titles

```text
Prevalence and Etiology of Eating Disorders in Polycystic Ovary Syndrome: A Scoping Review
Polycystic ovary syndrome and its multidimensional impacts on women’s mental health
Self-esteem and body image satisfaction in women with PCOS in the Middle East
```

---

### Example Paper-Specific Question

#### Selected Paper

```text
Prevalence of Body Dysmorphia in Polycystic Ovary Syndrome (PCOS) Patients
```

#### Question

```text
Summarise the aim, methodology, key findings, and conclusion of this paper.
```

#### Expected Output Type

```text
The answer should summarise only the selected paper and should not pull evidence from the wider database.
```

---

## Screenshots to Add

Add screenshots to a folder such as:

```text
docs/screenshots/
```

Recommended screenshots:

### 1. Dashboard / Stats View

File name:

```text
docs/screenshots/01-dashboard-stats.png
```

Screenshot should show:

* PCOS Research Assistant heading
* Stored papers count
* Embedded chunks count
* BiomedBERT label
* ChromaDB label

Add here:

```md
![Dashboard stats]("data\screenshots\dashboard_view.png")
```

---

### 2. Ask Database Tab

File name:

```text
data\screenshots\ask_database_1.png
data\screenshots\ask_database_2.png
```
### 3. Upload Paper Before Processing

File name:

```text
data\screenshots\upload.png
```
Its not 36
data\screenshots\upload_2.png

### 5. Stored Papers Table

File name:

```text
data\screenshots\paper_list_1.png
data\screenshots\paper_list_2.png
```

* Stored Papers tab selected
* Table of papers
* Columns for paper name, author, and year

### 6. Paper-Specific Q&A

File name:

```text
data\screenshots\paper_query_1.png
data\screenshots\paper_query_2.png
```




