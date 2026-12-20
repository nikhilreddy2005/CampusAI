import io
import sys
from unittest.mock import patch

import pytest

from scripts import run_local


@pytest.mark.parametrize("body, error", [
    (b'{"models":[{"name":"qwen2.5:1.5b"}]}', "Missing local model qwen2.5:3b"),
    (b'invalid', "Ollama unavailable"),
])
def test_hybrid_preflight_stops_before_services(tmp_path, monkeypatch, capsys, body, error):
    (tmp_path / ".local").mkdir()
    (tmp_path / ".local/research.sqlite3").touch()
    monkeypatch.setattr(run_local, "ROOT", tmp_path)
    monkeypatch.setattr(run_local, "port_free", lambda port: True)
    monkeypatch.setattr(sys, "argv", ["run_local", "--engine", "hybrid", "--corpus", "research"])
    monkeypatch.setenv("CAMPUSAI_LLM", "qwen2.5:3b")
    with patch.object(run_local.urllib.request, "urlopen", return_value=io.BytesIO(body)), patch.object(
            run_local.subprocess, "Popen") as launch:
        with pytest.raises(SystemExit) as exc:
            run_local.main()
        assert exc.value.code == 2
        launch.assert_not_called()
        assert error in capsys.readouterr().err
