"""Create a private standalone review form from the fixed research catalog."""
import json
from pathlib import Path
from campusai.catalog import load_chunks

private=Path("data/private")
questions=json.loads(Path("data/sources/question-bank-200.json").read_text(encoding="utf8"))["questions"]
rows=[dict(id=q["id"],scheme=q["scheme"],question=q["question"]) for q in questions]
chunks=[dict(chunk_id=c.id,document_id=c.document.id,version=c.document.version,page=c.page,
             scheme=c.document.scheme,pdf=c.document.path,text=c.text)
        for c in load_chunks(Path(".local/research.sqlite3")) if c.document.status=="research"]
if len(rows) != 200 or not chunks:
    raise ValueError("Missing questions or research documents")
import hashlib
for x in chunks:
    if Path(x["pdf"]).name != x["pdf"] or x["pdf"] not in ("regulations-2019-gec.pdf", "regulations-2024-cet.pdf"):
        raise ValueError("Unexpected source path")
locks = json.loads(Path("data/research/acquisition-lock.json").read_text())["records"]
for year in ("2019","2024"):
    doc = next(r for r in locks if r["id"] == ("regulations-2019-gec" if year=="2019" else "regulations-2024-cet"))
    pdf = private / "research" / (doc["id"]+".pdf")
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != doc["sha256"]:
        raise ValueError("Snapshot changed")
    sources = [x for x in chunks if x["scheme"] == year]
    if not sources or any(x["document_id"] != doc["id"] or x["pdf"] != pdf.name for x in sources):
        raise ValueError("Unexpected catalog")
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'">
<title>CampusAI | Independent review</title>
<style>
body{font:16px/1.52 system-ui;background:#f6f8fa;color:#162c41;margin:2% 4%}header,section{background:white;border:1px solid #d9e0e9;border-radius:12px;padding:20px}main{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px}button,input,textarea,select{font:inherit;padding:8px;border:1px solid #96aabc;border-radius:6px;max-width:100%;box-sizing:border-box}button{cursor:pointer;background:#135761;color:white}textarea,select{display:block;width:100%;margin-bottom:10px}small{color:#456375}article{border-top:1px solid #ddd;padding:10px 0}#list{max-height:65vh;overflow:auto}#status{color:#804318}h1,h2{line-height:1.25}button:disabled{opacity:.45}a{color:#135761}@media(max-width:850px){main{grid-template-columns:1fr}}
</style>
<header><strong>CampusAI / Independent snapshot review</strong>
<p>Review only the two institutional copies observed on 17 December 2026. Check the full PDF, including exceptions and adjacent pages. Record a reason for each unsupported question. Current eligibility and amendments are outside this exercise.</p>
<label>Reviewer alias <input id="reader" autocomplete="off"></label>
<button id="save">Export saved reviews</button> <label>Resume from export <input type="file" id="resume" accept=".json"></label>
<p id="status" role="status">Work stays in this tab. Export before closing or refreshing.</p></header>
<main><section><select id="pick" aria-label="Question"></select>
<button id="prev">Previous</button> <button id="next">Next</button> <b id="count"></b>
<h2 id="q"></h2><p id="scheme"></p>
<label>Decision<select id="decision"><option value="">Select after reading</option><option value="answerable">Answerable</option><option value="unanswerable">Unanswerable in this snapshot</option></select></label>
<label>Answer or reason<textarea id="answer" rows="5"></textarea></label>
<div id="proof"></div>
<label><input id="attest" type="checkbox"> I independently checked the relevant source and made this decision.</label>
<p><button id="record">Record review</button></p><small>Only recorded decisions are exported. Incomplete notes are discarded when switching questions.</small>
</section><section><a id="pdf" target="_blank" rel="noopener">Open full source PDF</a>
<p>Search the source text, then select a verbatim passage of at least 12 characters and click Add selection. Page numbers refer to the physical PDF.</p>
<input id="term" placeholder="Search text" aria-label="Search text"> <input type="number" min="1" id="pg" placeholder="Page" style="width:100px" aria-label="Physical page"><div id="list"></div></section></main>
<script>
const data=DATA_HERE;
const $=id=>document.getElementById(id), qs=data.rows, docs=data.chunks, reviews=new Map();
let current=0,proof=[];
const msg=s=>$('status').textContent=s;
function button(label,fn){const b=document.createElement('button');b.textContent=label;b.onclick=fn;return b}
function showProof(){
 $('proof').replaceChildren();
 proof.forEach((p,i)=>{const el=document.createElement('p');el.textContent='p. '+p.page+' / '+p.quote+' ';el.append(button('Remove',()=>{proof.splice(i,1);showProof()}));$('proof').append(el)})
}
function search(){
 const box=$('list');box.replaceChildren();
 const match=docs.filter(d=>d.scheme===qs[current].scheme&&(!$('pg').value||d.page===Number($('pg').value))&&d.text.toLowerCase().includes($('term').value.toLowerCase()));
 if(!match.length)box.textContent='No text matches. Check the PDF before deciding.';
 for(const d of match){
 const el=document.createElement('article'),p=document.createElement('p');p.textContent=d.text;
 const b=button('Add selection',()=>{
 const sel=window.getSelection(), quote=sel.toString().trim();
 if(!p.contains(sel.anchorNode)||!p.contains(sel.focusNode)||quote.length<12||!d.text.includes(quote))return msg('Select a passage within the same source block first.');
 proof.push({chunk_id:d.chunk_id,document_id:d.document_id,page:d.page,version:d.version,quote});showProof();msg('Citation added. Record the decision to save it in this tab.')});
 b.onmousedown=e=>e.preventDefault();el.append('Page '+d.page,p,b);box.append(el)}
}
function show(i){
 current=Math.max(0,Math.min(i,qs.length-1));const row=qs[current],r=reviews.get(row.id);
 $('pick').selectedIndex=current;$('q').textContent=row.question;$('scheme').textContent='Scheme '+row.scheme+' / '+row.id;
 $('pdf').href='research/'+encodeURIComponent(docs.find(x=>x.scheme===row.scheme).pdf);
 $('count').textContent=reviews.size+' of '+qs.length+' recorded';
 $('decision').value=r?.decision||'';$('answer').value=r?.gold_answer||r?.reason||'';$('attest').checked=false;
 proof=r?[...r.evidence]:[];$('term').value='';$('pg').value='';search();showProof()
}
qs.forEach((q,i)=>$('pick').add(new Option((i+1)+' / '+q.id,q.id)));
$('pick').onchange=()=>show($('pick').selectedIndex);$('prev').onclick=()=>show(current-1);$('next').onclick=()=>show(current+1);
$('pg').oninput=$('term').oninput=search;
$('record').onclick=()=>{
 const decision=$('decision').value,answer=$('answer').value.trim(),reviewer=$('reader').value.trim(),yes=decision==='answerable';
 if(!decision||!answer||!reviewer||!$('attest').checked||yes!==(proof.length>0))return msg('Enter reviewer, decision, answer or reason and confirm review. Include citations only for supported answers.');
 reviews.set(qs[current].id,{id:qs[current].id,decision,reviewer,independent_review_attested:true,gold_answer:yes?answer:null,reason:yes?null:answer,evidence:[...proof]});show(current+1);msg('Recorded locally. Export before closing.')
};
$('save').onclick=()=>{
 if(!reviews.size)return msg('Record a decision first.');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({reviews:[...reviews.values()]},null,2)],{type:'application/json'}));a.download='independent-reviews.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
};
$('resume').onchange=async()=>{
 try{const rows=JSON.parse(await $('resume').files[0].text()).reviews;
 if(reviews.size||!Array.isArray(rows)||rows.some(r=>!qs.some(q=>q.id===r.id)||!Array.isArray(r.evidence)||r.independent_review_attested!==true))throw Error();
 rows.forEach(r=>reviews.set(r.id,r));show(Math.max(0,qs.findIndex(q=>!reviews.has(q.id))));msg('Imported. Validate the export against the catalog before scoring.')}
 catch{msg('Use a previous review export in a fresh tab. Existing decisions are preserved.')}
};
show(0)
</script></html>"""
(private/"independent-review.html").write_text(html.replace("DATA_HERE",json.dumps(dict(rows=rows,chunks=chunks)).replace("<","\\u003c")),encoding="utf8")
