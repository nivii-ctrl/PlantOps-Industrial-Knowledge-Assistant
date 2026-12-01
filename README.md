# PlantOps — Industrial Knowledge Assistant

A Streamlit prototype that indexes industrial PDF manuals, SOPs, process guides and technical documents, then retrieves relevant passages for search, document briefs, comparison and grounded Q&A.

## Features
- Upload multiple PDF technical documents
- Extract text with page references and chunk it
- SQLite document/chunk library with duplicate detection
- Keyword (TF-IDF), semantic (Sentence Transformers), and hybrid retrieval
- Passage search with filename and page citations
- Extractive document brief
- Optional OpenAI grounded answers and document comparison
- CSV export and document deletion
- Lightweight manual retrieval-check tab


## Limitations
- No OCR for scanned PDFs
- Prototype retrieval; inspect passages and verify technical answers against the source documents
- No user authentication or multi-user deployment controls
- AI responses are not a substitute for approved operating procedures or safety review
- Retrieval check is manual and not a formal evaluation benchmark

