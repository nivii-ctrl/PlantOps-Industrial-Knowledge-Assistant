def summarize_chunks(chunks, max_sentences=12):
    text=" ".join(c["text"] for c in chunks)
    sentences=[s.strip() for s in text.replace("\n"," ").split(". ") if len(s.strip())>25]
    if not sentences:return "No text available to summarize."
    # Lightweight extractive ranking by frequency of terms
    import re,collections
    words=re.findall(r"\b[a-zA-Z]{3,}\b",text.lower())
    freq=collections.Counter(words)
    ranked=[]
    for i,s in enumerate(sentences):
        sw=re.findall(r"\b[a-zA-Z]{3,}\b",s.lower())
        score=sum(freq[w] for w in sw)/(len(sw)+1)
        ranked.append((score,i,s))
    selected=sorted(ranked,reverse=True)[:max_sentences]
    selected=sorted(selected,key=lambda x:x[1])
    return "\n\n".join("- "+s.rstrip(".")+"." for _,_,s in selected)
