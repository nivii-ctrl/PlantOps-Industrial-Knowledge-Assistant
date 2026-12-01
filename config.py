import os
DB_PATH=os.getenv("PLANTOPS_DB_PATH", "plantops.db")
EMBED_MODEL=os.getenv("PLANTOPS_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
CHUNK_SIZE=900
CHUNK_OVERLAP=150
TOP_K=6
