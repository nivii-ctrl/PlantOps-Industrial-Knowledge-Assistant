import re, math
from database import get_chunks
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def keyword_scores(query, texts):
    if not texts: return []
    try:
        vec=TfidfVectorizer(stop_words="english")
        matrix=vec.fit_transform(texts+[query])
        return cosine_similarity(matrix[-1],matrix[:-1]).flatten().tolist()
    except ValueError: return [0.0]*len(texts)

def semantic_scores(query,texts):
    try:
        from sentence_transformers import SentenceTransformer
        from config import EMBED_MODEL
        model=SentenceTransformer(EMBED_MODEL)
        emb=model.encode([query]+texts,normalize_embeddings=True)
        return (emb[1:]@emb[0]).tolist()
    except Exception:
        return [0.0]*len(texts)

def search_chunks(query,top_k=6,mode="Hybrid",chunks=None):
    chunks=chunks if chunks is not None else get_chunks()
    if not chunks:return []
    texts=[c["text"] for c in chunks]
    kw=keyword_scores(query,texts)
    sem=semantic_scores(query,texts) if mode in ("Hybrid","Semantic") else [0.0]*len(texts)
    if mode=="Keyword": scores=kw
    elif mode=="Semantic": scores=sem
    else: scores=[0.45*k+0.55*s for k,s in zip(kw,sem)]
    ranked=[]
    for c,k,s,score in zip(chunks,kw,sem,scores):
        x=dict(c); x["score"]=float(score); x["keyword_score"]=float(k); x["semantic_score"]=float(s)
        ranked.append(x)
    return sorted(ranked,key=lambda x:x["score"],reverse=True)[:top_k]
