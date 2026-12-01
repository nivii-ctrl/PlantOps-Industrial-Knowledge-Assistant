import fitz, hashlib
from config import CHUNK_SIZE, CHUNK_OVERLAP

def split_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    text=" ".join(text.split())
    if not text: return []
    out=[]; start=0
    while start<len(text):
        end=min(len(text),start+size)
        if end<len(text):
            boundary=text.rfind(" ",start,end)
            if boundary>start+size//2: end=boundary
        piece=text[start:end].strip()
        if piece: out.append(piece)
        if end>=len(text): break
        start=max(end-overlap,start+1)
    return out

def process_pdf(data, filename):
    doc=fitz.open(stream=data,filetype="pdf")
    digest=hashlib.sha256(data).hexdigest()
    pages=[]
    for i,page in enumerate(doc):
        text=page.get_text("text").strip()
        for chunk in split_text(text):
            pages.append((i+1,chunk))
    metadata={"pages":len(doc),"chunks":len(pages),"bytes":len(data)}
    if not pages:
        raise ValueError("No extractable text found. This may be a scanned PDF; OCR is not included in this MVP.")
    return pages,digest,metadata
