"""Model-free, extractive comparator. Returns evidence, not synthesized advice."""
import math
import re
from collections import Counter
from . import config
from .catalog import load_chunks, applicable
from .models import Citation, Claim

STOP = set("a an the is are was were of in on to for what when does do how can i my and must be it this that which from by as at will should university simulated fictional example demo synthetic document scheme semester actual ktu notice".split())

def terms(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+",text) if s.strip()]

class LexicalRetriever:
    def __init__(self, db=config.DB):
        self.chunks = {c.id:c for c in load_chunks(db)}

    def search(self, request, query=None, limit=5):
        candidates = [c for c in self.chunks.values() if applicable(c.document,request)]
        from .clauses import clause_candidates
        return self.rank(clause_candidates(request,candidates), query or request.question, limit)

    @staticmethod
    def rank(candidates, query, limit=5):
        q = set(terms(query))
        tokens = [Counter(terms(c.text)) for c in candidates]
        if not q or not tokens:
            return []
        lengths = [sum(t.values()) for t in tokens]
        avg = sum(lengths)/len(lengths) or 1
        frequencies = Counter(w for t in tokens for w in t.keys() & q)
        weights = {w: math.log(1 + (len(tokens)-df+.5)/(df+.5))
                   for w, df in frequencies.items()}
        scored = []
        for c,t,length in zip(candidates,tokens,lengths):
            if not q.intersection(t):
                continue
            score = 0.0
            for word in sorted(q.intersection(t)):
                idf = weights[word]
                tf = t[word]
                score += idf*tf*2.5/(tf+1.5*(.25+.75*length/avg))
            scored.append((score,c))
        return [c for _,c in sorted(scored,key=lambda x:(-x[0],x[1].id))[:limit]]

def supports_question(question, query, sentence, words, context):
    # A topic match alone cannot establish an amount or formatting requirement.
    if query & {"fee", "fees", "penalty", "cost", "marks", "font"}:
        if not (query & words & {"fee", "fees", "penalty", "cost", "marks", "font"}):
            return False
        value_text = re.sub(r"\b(?:19|20)\d{2}\s+scheme\b", "", sentence, flags=re.I)
        if not re.search(r"\d|\b(?:free|waived|none|no charge)\b", value_text, re.I):
            return False
    if re.match(r"(?:whose\s+approval|who\s+reviews?)\b", question.strip(), re.I):
        topics = query & {"registration", "laboratory", "scholarship", "hostel", "exam"}
        if not topics.issubset(context):
            return False
    if re.match(r"whose\s+approval\b", question.strip(), re.I):
        return bool(re.search(
            r"\b(?:advis[eo]r|instructor|principal|dean|supervisor)(?:'s)?\s+approval\b",
            sentence, re.I))
    if re.match(r"who\s+reviews?\b", question.strip(), re.I):
        # Account for passive wording such as "requests are reviewed by ...".
        if "late" in query and "late" not in words:
            return False
        return bool(query & words & {"requests", "applications", "appeals"}) and bool(
            re.search(r"\breviewed by \w+|\w+ reviews\b", sentence, re.I))
    overlap = len(query & words)
    return overlap >= 2 and overlap >= math.ceil(len(query)*.45)


class ExtractiveGenerator:
    def answer(self,request,chunks):
        query = set(terms(request.question))
        options = []
        for rank,c in enumerate(chunks):
            context = set(terms(c.text))
            for s in sentences(c.text):
                words = set(terms(s))
                if len(s)<12 or len(s)>800 or s.startswith("SYNTHETIC DEMONSTRATION"):
                    continue
                overlap = len(query & words)
                if supports_question(request.question, query, s, words, context):
                    options.append((overlap, -rank, -len(s), s,c))
        if not options:
            return []
        _,_,_,quote,c = max(options,key=lambda x:x[:4])
        d=c.document
        return [Claim(text=quote,citation=Citation(chunk_id=c.id,document_id=d.id,
            version=d.version,title=d.title,page=c.page,source_url=d.source_url,quote=quote))]

    def rewrite(self,question):
        return question
