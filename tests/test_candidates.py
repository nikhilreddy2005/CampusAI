import hashlib
import importlib.util
from pathlib import Path
import httpx
import pytest

spec=importlib.util.spec_from_file_location("fetch_candidates",Path(__file__).resolve().parents[1]/"scripts/fetch_candidates.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def entry(**kw):
    return {"id":"sample","url":"https://app.ktu.edu.in/downloads/example.pdf","kind":"pdf","status":"unverified",**kw}

def test_download_stays_unverified(tmp_path):
    body=b"%PDF-1.4\nfixture"
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,content=body))) as client:
        result=module.download(client,entry(),tmp_path)
    assert result["status"]=="unverified"
    assert result["sha256"]==hashlib.sha256(body).hexdigest()
    assert (tmp_path/"sample.pdf").read_bytes()==body

@pytest.mark.parametrize("changes",[{"id":"../escape"},{"url":"https://evil.example/file.pdf"},{"url":"http://app.ktu.edu.in/file.pdf"},{"status":"verified"}])
def test_invalid_candidate(changes):
    with pytest.raises(ValueError):
        module.validate(entry(**changes))

def test_reject_html(tmp_path):
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,text="<html>login</html>"))) as client:
        result=module.download(client,entry(),tmp_path)
    assert "error" in result and not (tmp_path/"sample.pdf").exists()

def test_redirect_not_followed(tmp_path):
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(302,headers={"location":"https://evil.example/"})),follow_redirects=False) as client:
        result=module.download(client,entry(),tmp_path)
    assert "error" in result
