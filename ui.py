import os
from datetime import date
import httpx
import streamlit as st

st.set_page_config(page_title="CampusAI",page_icon="🎓")
st.title("CampusAI")
st.caption("Local academic assistant • KTU B.Tech CSE • Not an official university service")
mode = st.sidebar.radio("Corpus",["verified","reference","research","demo"],format_func=lambda x: {"verified":"Verified university documents","reference":"Dated public-source notes (limited)","research":"Regulation research snapshots (not current policy)","demo":"Synthetic demo documents"}[x])
scheme = st.sidebar.selectbox("Scheme",["2024","2019"])
semester = st.sidebar.selectbox("Semester",[None,1,2,3,4,5,6,7,8],format_func=lambda x: str(x) if x else "Unspecified")
as_of = st.sidebar.date_input("As of",value=date.today())
if mode == "research":
    st.warning("Historical document research only. Mirrors and amendments have not been fully verified. Use the 2026-12-17 observation date. Do not rely on these excerpts for eligibility decisions.")
if mode == "reference":
    st.warning("Reference notes are paraphrased snapshots, not verified regulations. Select 2026-12-17 as the as-of date; consult the original source before acting.")
if mode == "demo":
    st.warning("DEMO ONLY — fictional documents; do not use for real academic decisions.")
question = st.text_area("Ask an academic question",max_chars=1000)
if st.button("Ask CampusAI",type="primary"):
    if len(question.strip()) < 3:
        st.info("Enter a question first.")
    else:
        try:
            with st.spinner("Searching applicable documents and checking evidence..."):
                response = httpx.post(os.getenv("CAMPUSAI_API","http://127.0.0.1:8000").rstrip("/")+"/ask",
                    json={"question":question,"scheme":scheme,"semester":semester,
                          "as_of":str(as_of),"mode":mode},timeout=800)
                response.raise_for_status()
                answer = response.json()
            if answer["status"]=="abstained":
                st.info(answer["reason"])
            else:
                for i,claim in enumerate(answer["claims"],1):
                    c = claim["citation"]
                    st.write(f"{i}. {claim['text']}")
                    with st.expander(f"Evidence {i}: {c['title']} • v{c['version']} • page {c['page']}"):
                        st.write(c["quote"])
                        if c["source_url"]:
                            st.link_button("Open source",c["source_url"])
            st.caption(f"Method: {answer.get('method') or 'no answer'}")
            st.caption(f"Retrieval attempts: {answer['attempts']} • {answer['latency_ms']} ms")
        except (httpx.HTTPError,ValueError):
            st.error("Local API unavailable or pipeline failed. Check API and Ollama logs.")
