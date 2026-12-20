"""Streamlit client. Questions are independent; history is session-local only."""
import json
import os
from html import escape
from pathlib import Path
from datetime import date
from urllib.parse import urlparse
import httpx
import streamlit as st
from campusai.preview import reading_view

st.set_page_config(page_title="CampusAI",page_icon="🎓",layout="wide")
st.html("""
<style>
[data-testid="stMainBlockContainer"], .main .block-container {
    max-width: 68rem; margin-inline: auto; padding-top: 4rem; padding-bottom: 3rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top: 2rem}
.campus-heading {font-size: 2rem; font-weight: 750; letter-spacing: -.04em; line-height: 1.2}
.campus-heading span {color: #168477}
.campus-question {font-size: 1.15rem; font-weight: 650; line-height: 1.5; overflow-wrap: anywhere}
.campus-answer {border-inline-start: 3px solid #159885; padding-inline-start: 1rem;
    font-size: 1.08rem; line-height: 1.65; max-width: 80ch; overflow-wrap: anywhere}
.campus-answer strong {background: rgba(20,184,166,.15); border-radius: .25rem; padding: .08rem .18rem}
[data-testid="stBaseButton-primary"] {background: #10695f; border-color: #10695f; color: white}
[data-testid="stBaseButton-primary"]:hover {background: #09534b; border-color: #09534b}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {color: #168477}
[data-baseweb="tab-highlight"] {background-color: #168477}
@media(max-width: 640px) {
    [data-testid="stMainBlockContainer"] {padding-inline: 1rem}
    .campus-answer {font-size: 1rem}
}
</style>
""")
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
    "research":"How many activity points does a lateral-entry B.Tech student need?",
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
        if request["mode"]=="research" and request["scheme"]=="2019":
            from campusai.clauses import requested_clauses
            sections = {a for claim in answer["claims"] for a,b in requested_clauses(claim["text"])}
            if 9 in sections or "transfer" in request["question"].casefold():
                st.warning("Historical transfer rule. Order 1925/2022/KTU supersedes the original transfer provisions. Check later orders before relying on this excerpt.")
                st.link_button("Read the 2022 transfer order", "https://www.cet.ac.in/wp-content/uploads/2022/08/1925-2022-KTU.pdf")
        for i,claim in enumerate(answer["claims"],1):
            c=claim["citation"]
            locator, body = reading_view(request["question"], claim["text"])
            # Only the escaped text and fixed emphasis tags from reading_view are rendered.
            st.html(f'<div class="campus-answer">{body}</div>')
            ref = f" · {locator}" if locator else ""
            with st.expander(f"Source {i}{ref} · Page {c['page']} · Full excerpt"):
                st.text(f"{c['title']} · {c['version']}")
                st.text(c["quote"])
                st.caption(f"Chunk: {c['chunk_id']}")
                link=source_link(c.get("source_url"),c["page"],request["mode"])
                if link:
                    st.link_button("Open original source",link)
    with st.expander("Response details"):
        st.text(f"Method: {answer.get('method') or 'not reported'}\nAttempts: {answer['attempts']}\nTime: {answer['latency_ms']/1000:.2f} s")

health=get("/health")
catalog=get("/catalog") if health else None
documents=(catalog or {}).get("documents",[])
collections = {"verified":"Verified sources", "research":"Research snapshots",
               "reference":"Reference notes", "demo":"Demo"}
st.sidebar.subheader("Search settings")
indexed = {d["status"] for d in documents}
initial = next((name for name in ("verified", "research", "demo", "reference") if name in indexed), "demo")
mode=st.sidebar.selectbox("Document collection",list(LABELS),index=list(LABELS).index(initial),
                          format_func=collections.get)
scheme=st.sidebar.selectbox("Academic scheme",["2024","2019"])
semester=st.sidebar.selectbox("Semester",[None,1,2,3,4,5,6,7,8],format_func=lambda x:str(x) if x else "Unspecified")
if mode in {"reference","research","demo"}:
    default=SNAPSHOT
else:
    default=date.today()
as_of=st.sidebar.date_input("As-of date",value=default,key="date-"+mode)
st.sidebar.divider()
st.sidebar.caption("Local API online" if health else "Local API offline")
if health:
    st.sidebar.caption(f"{health.get('engine','-').capitalize()} search · {len(documents)} indexed documents")
if st.sidebar.button("Clear session history"):
    st.session_state.history=[]
    st.rerun()
st.sidebar.caption("Local session only. Questions are independent; no chat history is sent to the model.")
st.html('<div class="campus-heading" role="heading" aria-level="1">Campus<span>AI</span></div>')
st.caption("KTU B.Tech CSE · Academic regulations · Local research prototype")
st.warning(WARNINGS[mode])
available=[d for d in documents if d["status"]==mode and d["scheme"] in ("all",scheme)
    and (d["semester"] is None or d["semester"]==semester)
    and d["effective_from"]<=str(as_of) and (d["effective_to"] is None or str(as_of)<d["effective_to"])]
if health is None:
    st.error("Cannot reach the local API. Start it using the project launcher or uvicorn.")
elif not available:
    st.info("No matching indexed documents for the selected collection, scheme and date. Choose another collection or ingest the required sources.")
tabs=st.tabs(["Ask CampusAI","Source library","Evaluation","About & limitations"])
with tabs[0]:
    def use_example(prompt=None, when=None):
        st.session_state.question=prompt or EXAMPLES[mode]
        if when:
            st.session_state["date-"+mode]=when

    if mode == "demo" and scheme == "2024":
        st.caption("Try the same question on two dates, then ask for a detail missing from the source.")
        current, old, missing = st.columns(3)
        current.button("Latest demo deadline", on_click=use_example, args=(EXAMPLES[mode], SNAPSHOT))
        old.button("Earlier demo deadline", on_click=use_example, args=(EXAMPLES[mode], date(2025,12,17)))
        missing.button("Missing fee", on_click=use_example, args=("How much is the course registration fee?", SNAPSHOT))
    elif mode == "research":
        st.caption("Choose an example, then search and expand its source to check the wording.")
        topics = {
            "2024": [("Activity points", EXAMPLES[mode]), ("Elective enrolment", "How many students are needed to offer a Programme Elective course?")],
            "2019": [("Minor registration", "When should I register for a Minor in Engineering?"), ("Honours", "What CGPA is required for the award of B.Tech Honours?")],
        }
        for col, (label, prompt) in zip(st.columns(2), topics[scheme]):
            col.button(label, on_click=use_example, args=(prompt, SNAPSHOT))
    question=st.text_area("Academic question",max_chars=1000,key="question",placeholder=EXAMPLES[mode])
    search, example = st.columns([1, 2])
    example.button("Use example", on_click=use_example)
    if search.button("Search evidence",type="primary",disabled=not health or not available,use_container_width=True):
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
            req = entry["request"]
            st.caption(f"{LABELS[req['mode']]} · {req['scheme']} scheme · {req['as_of']}")
            st.html(f'<div class="campus-question">{escape(req["question"])}</div>')
            show_answer(entry["answer"],entry["request"])
    if st.session_state.history:
        st.download_button("Export session as JSON",json.dumps(st.session_state.history,indent=2,ensure_ascii=False),
            file_name="campusai-session.json",mime="application/json")
with tabs[1]:
    preview = Path(__file__).resolve().parent / ".local/curriculum-preview.json"
    if mode == "research" and preview.is_file():
        with st.expander("CSE curriculum preview · Unverified"):
            st.warning("Partial extraction only. Check credits, course options and semester against the PDF. These rows are excluded from answers.")
            try:
                rows = json.loads(preview.read_text(encoding="utf-8"))
                selected = [{k: row[k] for k in ("semester","code","title","credits","hours","page")}
                            for row in rows if row["status"]=="unverified" and row["scheme"]==scheme
                            and (semester is None or row["semester"]==semester)]
                if selected:
                    st.dataframe(selected, hide_index=True, use_container_width=True)
                else:
                    st.info("No preview rows for this selection. This does not imply there are no courses.")
                url = {"2019":"https://gecskp.ac.in/pdf/cse/BTech2019Curriculum-CSE.pdf",
                       "2024":"https://www.meaec.edu.in/uploads/CURRICULAM2024.pdf"}[scheme]
                st.link_button("Open curriculum PDF", url)
            except (OSError, ValueError, KeyError, TypeError):
                st.info("Curriculum preview unavailable. Rebuild it from the original PDFs.")
    st.subheader("Applicable source catalog")
    if available:
        for doc in available:
            with st.container(border=True):
                st.text(doc["title"])
                st.caption(f"Scheme {doc['scheme']} | Version {doc['version']} | {doc['chunks']} indexed passages")
                if mode == "research":
                    st.caption(f"Snapshot observed {doc['effective_from']}")
                else:
                    st.caption(f"From {doc['effective_from']} until {doc['effective_to'] or 'open end'}")
    else:
        st.info("No eligible sources for the current settings.")
    with st.expander("All indexed non-private source metadata"):
        if documents:
            st.json(documents, expanded=False)
with tabs[2]:
    st.subheader("How well did CampusAI answer new questions?")
    st.caption("Saved first run on 12 new questions across two regulation snapshots. Qwen 2.5 3B with hybrid retrieval and reranking.")
    total, support, reject = st.columns(3)
    total.metric("Overall", "8 / 12")
    support.metric("Supported answers", "5 / 6")
    reject.metric("Correct abstentions", "3 / 6")
    st.write("Three unsupported questions received answers about related topics. One answer included matching evidence but failed the full citation check.")
    st.write("These provisional labels have no independent human review. The sample is too small to estimate general accuracy.")
    st.link_button("Inspect the first evaluation run", "https://github.com/nikhilreddy2005/CampusAI/actions/runs/50594454487")
    st.divider()
    st.subheader("What the search covers")
    st.write("The 200-file review queue is separate from search. Only documents in the Source library can supply answers. Research mode covers two historical regulation copies with incomplete amendment checks.")
with tabs[3]:
    st.markdown("**Pipeline:** PDF extraction → metadata scope → chunking → BM25 / dense retrieval → fusion → optional reranking → local evidence selection.")
    st.write("The assistant displays exact excerpts, not unconstrained generated advice. Evidence matching does not guarantee relevance, complete reasoning or current policy. A reference note is a paraphrase, and its page number is a local note locator.")
    st.write("No paid inference API is required. First-time downloads need internet access. The API and UI are designed for local use only; there is no public multi-user security or official university affiliation.")
    st.caption("See Evaluation for the first run on new questions and its limitations.")
