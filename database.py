import sqlite3, json, hashlib
from config import DB_PATH

def conn():
    c=sqlite3.connect(DB_PATH)
    c.row_factory=sqlite3.Row
    return c

def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS documents(
        id INTEGER PRIMARY KEY, filename TEXT, digest TEXT UNIQUE, metadata TEXT, uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS chunks(
        id INTEGER PRIMARY KEY, document_id INTEGER, filename TEXT, page INTEGER, text TEXT,
        FOREIGN KEY(document_id) REFERENCES documents(id))""")

def add_document(filename,digest,metadata,pages):
    with conn() as c:
        if c.execute("SELECT id FROM documents WHERE digest=?",(digest,)).fetchone():
            return "Skipped duplicate (same file already indexed)"
        cur=c.execute("INSERT INTO documents(filename,digest,metadata) VALUES(?,?,?)",(filename,digest,json.dumps(metadata)))
        doc_id=cur.lastrowid
        for page,text in pages:
            c.execute("INSERT INTO chunks(document_id,filename,page,text) VALUES(?,?,?,?)",(doc_id,filename,page,text))
        return f"Indexed {len(pages)} page(s)"

def get_documents():
    with conn() as c:
        rows=c.execute("SELECT id,filename,metadata,uploaded_at FROM documents ORDER BY uploaded_at DESC").fetchall()
    return [dict(r) for r in rows]

def get_chunks(filename=None):
    with conn() as c:
        if filename:
            rows=c.execute("SELECT id,filename,page,text FROM chunks WHERE filename=? ORDER BY page,id",(filename,)).fetchall()
        else:
            rows=c.execute("SELECT id,filename,page,text FROM chunks ORDER BY filename,page,id").fetchall()
    return [dict(r) for r in rows]

def delete_document(filename):
    with conn() as c:
        c.execute("DELETE FROM chunks WHERE filename=?",(filename,))
        c.execute("DELETE FROM documents WHERE filename=?",(filename,))

def export_chunks():
    import pandas as pd, io
    df=pd.DataFrame(get_chunks())
    return df.to_csv(index=False).encode("utf-8")
