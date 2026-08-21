# SmartStudy AI

An AI-powered study companion. Upload a PDF or PPTX and get a grounded summary, ask questions about the content, generate auto-graded quizzes, and track your topic-by-topic mastery over time.

Built for the Applied AI Internship - Final Project Submission.

## Overview

**Problem:** Students spend hours passively reading long PDFs/slide decks, with no efficient way to check how well they actually understood the material before an exam.

**Approach:** A Retrieval-Augmented Generation (RAG) pipeline, the uploaded document is chunked, embedded locally, and indexed in a vector database. Every summary, answer, and quiz question is grounded in retrieved chunks from that document, not the model's general memory. The LLM layer is provider-agnostic (Gemini or Azure OpenAI, switchable via one config value).

## Features
- 📝 Whole-document or topic-specific summaries
- 💬 Grounded Q&A (chat-style), with an optional general-knowledge fallback, clearly labeled when used
- 🧠 Auto-generated, auto-graded multiple-choice quizzes (whole-document or topic-specific)
- 📊 Performance dashboard tracking per-topic mastery over time

## Tech Stack
- **UI:** Streamlit (multipage), custom navy/amber theme via `.streamlit/config.toml` + injected CSS
- **Extraction:** PyMuPDF (`pymupdf`) for PDF, python-pptx for PPTX
- **Chunking:** LangChain (`langchain-text-splitters`) RecursiveCharacterTextSplitter
- **Embeddings:** LangChain (`langchain-huggingface`) HuggingFaceEmbeddings, `all-MiniLM-L6-v2` (local, free)
- **Vector store:** LangChain (`langchain-chroma`) over ChromaDB
- **LLM:** Google Gemini API via LangChain (`langchain-google-genai`), or Azure OpenAI via the `openai` SDK swappable through one config value, with graceful rate-limit/error handling
- **Tracking:** SQLite + Plotly

## Error Handling
LLM calls (rate limits, invalid keys, malformed responses) are caught and converted into a single `LLMError` type with a user-facing message, so failures show a clean in-app notice instead of a raw traceback during the live demo.

## Data

No custom dataset is used for training, the LLM is pretrained. Each uploaded PDF/PPTX becomes the live retrieval corpus for that session, processed at runtime. For testing, sample academic PDFs from [MIT OpenCourseWare](https://ocw.mit.edu/) and research papers were used.

## Installation

```bash
git clone https://github.com/SyedNasirAliShah/SmartStudy-AI.git
cd SmartStudy-AI

# using uv
uv sync
```

Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
```
Get a free Gemini key at [ai.google.dev](https://ai.google.dev/).

## Usage

```bash
streamlit run src/smartstudy_ai/app.py
```
1. Upload a PDF or PPTX (10MB limit)
2. Go to **Upload and Summary** → generate a summary (whole document or by topic)
3. Go to **Ask Questions** → chat with the document; toggle general-knowledge fallback if needed
4. Go to **Quiz** → generate and take an auto-graded quiz
5. Go to **Performance Dashboard** → view mastery per topic

## Project Structure
```
SmartStudy-AI/
├── src/smartstudy_ai/
│   ├── app.py
│   ├── config.py
│   ├── modules/        # core logic: extraction, chunking, embeddings, RAG, LLM, quiz, tracker
│   ├── pages/           # Streamlit pages
│   └── utils/            # logging, validation, styling
├── .streamlit/config.toml
├── pyproject.toml / uv.lock
└── README.md
```

## Key Learnings
- Strict RAG grounding prevents hallucination but can over-refuse valid reflective questions, solved with an explicit, labeled fallback toggle.
- LLM JSON output isn't always schema-consistent across providers, solved with a normalization layer before quiz scoring.
- Abstracting the LLM behind one interface made switching providers (Gemini ↔ Azure) a one-line change.

## License
Educational project - Applied AI Internship submission.
