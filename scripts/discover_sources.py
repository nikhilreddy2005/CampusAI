"""Bounded single-hop discovery. No login, recursive crawl or automatic trust promotion."""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urlunsplit,unquote
import httpx

ROOT=Path(__file__).resolve().parents[1]
MAX_HTML=2*1024*1024
MATCH=re.compile(r"ktu|b[ ._-]?tech|syllab|curricul|regulat|calendar|circular|honou?r|minor|exam|academic|order|credit|cse|computer",re.I)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href=None
        self.parts=[]
        self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.href=dict(attrs).get("href")
            self.parts=[]
    def handle_data(self,data):
        if self.href:
            self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=="a" and self.href:
            self.links.append((self.href," ".join(self.parts).strip()))
            self.href=None

def canonical(base,href,allowed):
    try:
        url=urlsplit(urljoin(base,href))
        if url.scheme!="https" or url.hostname not in allowed or url.username or url.password or url.port not in (None,443):
            return None
        if not unquote(url.path).lower().endswith(".pdf"):
            return None
        return urlunsplit(("https",url.netloc,url.path,url.query,""))
    except ValueError:
        return None

def extract(base,html,allowed):
    parser=Links()
    parser.feed(html)
    for href,title in parser.links:
        url=canonical(base,href,allowed)
        if url and MATCH.search(unquote(url)+" "+title):
            yield {"url":url,"title":title or unquote(urlsplit(url).path.rsplit("/",1)[-1]),"discovered_on":base,
                "id":"discovered-"+hashlib.sha256(url.encode()).hexdigest()[:20],"status":"unverified"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--limit",type=int,default=200,choices=range(1,201))
    p.add_argument("--output",type=Path,default=ROOT/"data/private/discovery.json")
    args=p.parse_args()
    seeds=json.loads((ROOT/"data/sources/discovery-seeds.json").read_text(encoding="utf-8"))["seeds"]
    allowed={urlsplit(x["url"]).hostname for x in seeds}
    records={}
    reports=[]
    with httpx.Client(timeout=15,follow_redirects=False,trust_env=False) as client:
        for seed in seeds:
            try:
                with client.stream("GET",seed["url"]) as response:
                    response.raise_for_status()
                    content=bytearray()
                    for part in response.iter_bytes():
                        if len(content)+len(part)>MAX_HTML:
                            raise ValueError("Page exceeds HTML limit")
                        content.extend(part)
                    html=content.decode(response.encoding or "utf-8",errors="replace")
                found=list(extract(seed["url"],html,allowed))
                for x in found:
                    if len(records)>=args.limit:
                        break
                    records.setdefault(x["url"],x)
                reports.append({"url":seed["url"],"matches":len(found)})
            except (httpx.HTTPError,ValueError) as exc:
                reports.append({"url":seed["url"],"error":str(exc)})
    payload={"status":"candidate URLs only; exact-file duplicates and applicability require review","target":args.limit,
        "count":len(records),"sources":list(records.values()),"seed_reports":reports}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(json.dumps(payload,indent=2))

if __name__=="__main__":
    main()
