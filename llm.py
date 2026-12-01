import os
from dotenv import load_dotenv
load_dotenv()

def _context(hits):
    return "\n\n".join(f"[{h.get('filename','document')}, page {h.get('page','?')}]\n{h['text']}" for h in hits)

def _client():
    key=os.getenv("OPENAI_API_KEY")
    if not key:return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=key)
    except Exception:return None

def answer_question(question,hits):
    context=_context(hits)
    client=_client()
    if not client:
        return "No OpenAI API key configured. Here are the most relevant retrieved passages:\n\n"+context, hits
    prompt=f"""Answer using ONLY the technical excerpts below. If they do not contain enough information, state that clearly. Do not invent plant operating values or safety procedures. Cite source filename and page in the answer.

EXCERPTS:
{context}

QUESTION: {question}"""
    response=client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),temperature=0.2,messages=[{"role":"system","content":"You are a careful industrial technical-document assistant. Never fabricate parameters, procedures, or safety advice. Use only provided excerpts and cite sources."},{"role":"user","content":prompt}])
    return response.choices[0].message.content,hits

def compare_documents(names,focus,hits):
    q=f"Compare these documents with focus on {focus or 'their key technical differences'}. Use a table when helpful. Do not infer missing values."
    return answer_question(q,hits)

def troubleshoot(problem,hits):
    q=f"""For this reported issue: {problem}
Create a cautious troubleshooting summary with: possible causes explicitly supported by excerpts, checks mentioned in excerpts, and what information is missing. Do not prescribe unsafe actions."""
    return answer_question(q,hits)
