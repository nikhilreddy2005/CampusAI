import importlib.util
from pathlib import Path
import pytest
spec=importlib.util.spec_from_file_location("audit_installed",Path(__file__).resolve().parents[1]/"scripts/audit_installed.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def test_cpu_upstream_mapping_preserves_distribution():
    assert m.audit_inventory([("torch","2.16.0+cpu"),("HTTPX","0.28.1")])==[
        {"name":"httpx","installed":"0.28.1","audit_version":"0.28.1"},
        {"name":"torch","installed":"2.16.0+cpu","audit_version":"2.16.0"}]

def test_reject_unknown_vendor_suffix():
    with pytest.raises(ValueError):
        m.audit_inventory([("other","1.0+custom")])
