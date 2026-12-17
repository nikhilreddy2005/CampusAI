"""Streamlit client. Questions are independent; history is session-local only."""
import json
import os
from datetime import date
from urllib.parse import urlparse
import httpx
import streamlit as st

st.set_page_config(page_title="CampusAI",page_icon="🎓",layout="wide")
API=os.getenv("CAMPUSAI_API","http://127.0.0.1:8000").rstrip("/")
SNAPSHOT=date(2026,12,17)
LABELS={"verified":"Verified university documents","reference":"Public-source reference notes",
    "research":"Academic regulation research snapshots","demo":"Fictional demonstration"}
WARNINGS={
    "verified":"Only reviewed, applicable official sources are eligible. The initial release has no verified regulation corpus.",
    "reference":"Paraphrased source notes, not verified university rules. Use the observation date 17 December 2026.",
    "research":"Institutional regulation copies with incomplete amendment verification. Historical research only; not current student eligibility advice.",
    "demo":"Fictional example documents. Do not use for real academic decisions.",
}
EXAMPLES={
    "verified":"What are the academic requirements for graduation?",
    "reference":"Where is my student profile on the portal?",
    "research":"What does R10.1 say about activity points?",
    "demo":"When does the simulated course registration window close?",
}
if "history" not in st.session_state:
    st.session_state.history=[]

def get(path):
    try:
        response=httpx.get(API+path,timeout=3)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError,ValueError):
        return None

def source_link(url,page,mode):
    if not url:
        return None
    parsed=urlparse(url)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password:
        return None
    if mode in {"research","verified"} and parsed.path.lower().endswith(".pdf"):
        return url.split("#")[0]+f"#page={page}"
    return url

def show_answer(answer,request):
    if answer["status"]=="abstained":
        st.info(answer["reason"])
    else:
        for i,claim in enumerate(answer["claims"],1):
            c=claim["citation"]
            # Treat evidence as plain text, not executable HTML or Markdown.
            st.text(claim["text"])
            with st.expander(f"Source {i} · {c['title']} · {c['version']} · page {c['page']}"):
                st.text(c["quote"])
                st.caption(f"Chunk: {c['chunk_id']}")
                link=source_link(c.get("source_url"),c["page"],request["mode"])
                if link:
                    st.link_button("Open original source",link)
    st.caption(f"{LABELS[request['mode']]} · scheme {request['scheme']} · {request['as_of']} · method {answer.get('method') or 'not reported'} · {answer['attempts']} attempt(s) · {answer['latency_ms']:.1f} ms")

health=get("/health")
catalog=get("/catalog") if health else None
documents=(catalog or {}).get("documents",[])
st.sidebar.title("Query settings")
mode=st.sidebar.selectbox("Document collection",list(LABELS),format_func=LABELS.get)
scheme=st.sidebar.selectbox("Academic scheme",["2024","2019"])
semester=st.sidebar.selectbox("Semester",[None,1,2,3,4,5,6,7,8],format_func=lambda x:str(x) if x else "Unspecified")
if mode in {"reference","research","demo"}:
    default=SNAPSHOT
else:
    default=date.today()
as_of=st.sidebar.date_input("As-of date",value=default,key="date-"+mode)
if st.sidebar.button("Clear session history"):
    st.session_state.history=[]
    st.rerun()
st.sidebar.caption("Local session only. Questions are independent; no chat history is sent to the model.")
st.title("CampusAI")
st.caption("University Academic Intelligence Assistant · KTU B.Tech CSE · Local research prototype")
a,b,c=st.columns(3)
a.metric("Local API","Online" if health else "Offline")
b.metric("Engine",(health or {}).get("engine","—"))
c.metric("Indexed documents",len(documents) if catalog is not None else "—")
st.warning(WARNINGS[mode])
available=[d for d in documents if d["status"]==mode and d["scheme"] in ("all",scheme)
    and (d["semester"] is None or d["semester"]==semester)
    and d["effective_from"]<=str(as_of) and (d["effective_to"] is None or str(as_of)<d["effective_to"])]
if health is None:
    st.error("Cannot reach the local API. Start it using the project launcher or uvicorn.")
elif not available:
    st.info("No matching indexed documents for the selected collection, scheme and date. Choose another collection or ingest the required sources.")
tabs=st.tabs(["Ask CampusAI","Source library","About & limitations"])
with tabs[0]:
    if st.button("Use example question"):
        st.session_state.question=EXAMPLES[mode]
    question=st.text_area("Academic question",max_chars=1000,key="question",placeholder=EXAMPLES[mode])
    if st.button("Search evidence",type="primary",disabled=health is None):
        if len(question.strip())<3:
            st.info("Enter a question with at least three characters.")
        else:
            request={"question":question.strip(),"scheme":scheme,"semester":semester,
                "as_of":str(as_of),"mode":mode}
            try:
                with st.spinner("Retrieving and checking applicable evidence..."):
                    response=httpx.post(API+"/ask",json=request,timeout=800)
                    response.raise_for_status()
                    answer=response.json()
                st.session_state.history.append({"request":request,"answer":answer})
                st.session_state.history=st.session_state.history[-30:]
            except (httpx.HTTPError,ValueError):
                st.error("Local pipeline failed. Check API and Ollama logs, model downloads and the selected catalog.")
    for entry in reversed(st.session_state.history):
        with st.container(border=True):
            st.text(entry["request"]["question"])
            show_answer(entry["answer"],entry["request"])
    if st.session_state.history:
        st.download_button("Export session as JSON",json.dumps(st.session_state.history,indent=2,ensure_ascii=False),
            file_name="campusai-session.json",mime="application/json")
with tabs[1]:
    st.subheader("Applicable source catalog")
    if available:
        st.dataframe(available,hide_index=True,use_container_width=True)
    else:
        st.info("No eligible sources for the current settings.")
    with st.expander("All indexed non-private source metadata"):
        if documents:
            st.dataframe(documents,hide_index=True,use_container_width=True)
with tabs[2]:
    st.markdown("**Pipeline:** PDF extraction → metadata scope → chunking → BM25 / dense retrieval → fusion → optional reranking → local evidence selection.")
    st.write("The assistant displays exact excerpts, not unconstrained generated advice. Evidence matching does not guarantee relevance, complete reasoning or current policy. A reference note is a paraphrase, and its page number is a local note locator.")
    st.write("No paid inference API is required. First-time downloads need internet access. The API and UI are designed for local use only; there is no public multi-user security or official university affiliation.")
    st.link_button("Measured evaluations and limitations","https://github.com/nikhilreddy2005/CampusAI/blob/main/docs/results.md")
