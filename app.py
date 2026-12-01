import streamlit as st
import pandas as pd
from database import init_db, add_document, get_documents, get_chunks, delete_document, export_chunks
from pdf_processor import process_pdf
from retrieval import search_chunks
from summarizer import summarize_chunks
from llm import answer_question, compare_documents, troubleshoot
from utils import format_sources

st.set_page_config(page_title="PlantOps | Industrial Knowledge Assistant", page_icon="🏭", layout="wide")
init_db()
st.title("🏭 PlantOps")
st.caption("Industrial document intelligence — search manuals, SOPs, process guides and troubleshooting knowledge.")

with st.sidebar:
    st.header("Add technical documents")
    uploaded = st.file_uploader("Upload PDF manuals / SOPs", type=["pdf"], accept_multiple_files=True)
    if uploaded:
        if st.button("Process uploaded PDFs", type="primary"):
            progress=st.progress(0)
            for i, f in enumerate(uploaded):
                try:
                    pages, digest, meta = process_pdf(f.getvalue(), f.name)
                    result=add_document(f.name, digest, meta, pages)
                    st.write(f"**{f.name}:** {result}")
                except Exception as e:
                    st.error(f"{f.name}: {e}")
                progress.progress((i+1)/len(uploaded))
            st.rerun()
    st.divider()
    st.caption("Works without an API key for document search and extractive summaries. Configure OpenAI for grounded AI answers.")

docs=get_documents()
st.metric("Documents indexed", len(docs))
if not docs:
    st.info("Upload plant manuals, operating procedures, equipment guides, safety instructions or process documents to begin.")
    st.stop()

tab_search, tab_summary, tab_compare, tab_library, tab_eval = st.tabs(["Search & Ask", "Document Brief", "Compare", "Library", "Retrieval Check"])

with tab_search:
    query=st.text_input("Search or ask a technical question", placeholder="e.g., What causes excessive slag foaming?")
    mode=st.radio("Retrieval method", ["Hybrid", "Keyword", "Semantic"], horizontal=True)
    top_k=st.slider("Relevant passages", 3, 12, 6)
    if query:
        hits=search_chunks(query, top_k=top_k, mode=mode)
        st.subheader("Retrieved passages")
        for h in hits:
            with st.expander(f"{h['filename']} — page {h['page']} | score {h['score']:.3f}"):
                st.write(h["text"])
        st.subheader("Answer")
        if st.button("Generate grounded answer"):
            with st.spinner("Building answer from retrieved passages..."):
                response, sources=answer_question(query, hits)
            st.markdown(response)
            st.markdown("**Sources**")
            st.markdown(format_sources(sources))
    else:
        st.caption("Search results are ranked from your uploaded technical documents.")

with tab_summary:
    selected=st.selectbox("Choose a document", [d["filename"] for d in docs])
    if selected:
        chunks=get_chunks(filename=selected)
        st.write(f"Indexed {len(chunks)} passages.")
        if st.button("Create document brief"):
            st.markdown(summarize_chunks(chunks))
            if st.button("Ask AI for a technical brief"):
                brief, sources=answer_question("Provide a structured technical brief: purpose, process/equipment, operating parameters, key precautions and troubleshooting points.", chunks[:12])
                st.markdown(brief)
                st.markdown(format_sources(sources))

with tab_compare:
    names=[d["filename"] for d in docs]
    selected_compare=st.multiselect("Select documents to compare", names, max_selections=4)
    focus=st.text_input("Comparison focus", placeholder="e.g., operating procedure, temperature range, equipment differences")
    if len(selected_compare)>=2 and st.button("Compare selected documents"):
        context=[]
        for name in selected_compare:
            context += get_chunks(filename=name)[:8]
        with st.spinner("Comparing documents..."):
            result, sources=compare_documents(selected_compare, focus, context)
        st.markdown(result)
        st.markdown(format_sources(sources))

with tab_library:
    st.dataframe(pd.DataFrame(docs), use_container_width=True, hide_index=True)
    csv=export_chunks()
    st.download_button("Download indexed passages (CSV)", csv, "plantops_index.csv", "text/csv")
    delete_name=st.selectbox("Delete a document", ["—"]+[d["filename"] for d in docs])
    if delete_name!="—" and st.button("Delete selected document"):
        delete_document(delete_name)
        st.success("Document deleted.")
        st.rerun()

with tab_eval:
    st.markdown("### Quick retrieval check")
    st.caption("Use this to inspect whether a query retrieves passages that appear relevant. This is a lightweight manual check, not a formal benchmark.")
    eval_q=st.text_input("Test query", key="eval_query")
    if eval_q:
        results=search_chunks(eval_q, top_k=5, mode="Hybrid")
        for i,r in enumerate(results,1):
            st.write(f"**{i}. {r['filename']} — p.{r['page']} (score {r['score']:.3f})**")
            st.write(r["text"][:700])
