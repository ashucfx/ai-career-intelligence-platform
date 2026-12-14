import socket
import pytest
import httpx
from functools import partial

from career_intelligence.services.job_source import JobSourceError, _validate_public_url, fetch_job_text


def test_manual_job_input_validation():
    from career_intelligence.services.job_source import analyze_job
    job = analyze_job("Platform Engineer\nRequired: Python\nPreferred: AWS\nYou will build deployment tools")
    assert job.title == "Platform Engineer"
    assert any(req.priority == "required" for req in job.requirements)
    assert "Python" in job.technical_skills


def test_redirect_to_private_address_rejected(monkeypatch):
    calls = {"n": 0}
    def fake_resolve(host, *args, **kwargs):
        calls["n"] += 1
        address = "93.184.216.34" if host == "public.example" else "127.0.0.1"
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443))]
    monkeypatch.setattr(socket, "getaddrinfo", fake_resolve)
    transport = httpx.MockTransport(lambda request: httpx.Response(302, headers={"location": "https://localhost/admin"}))
    import career_intelligence.services.job_source as module
    monkeypatch.setattr(module.httpx, "Client", partial(httpx.Client, transport=transport))
    with pytest.raises(JobSourceError):
        fetch_job_text("https://public.example/job")


def test_private_url_and_credentials_rejected(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.2", 443))])
    with pytest.raises(JobSourceError):
        _validate_public_url("https://example.com")
    with pytest.raises(JobSourceError):
        _validate_public_url("https://user:pass@example.com/job")


def test_url_extraction_with_mocked_http(monkeypatch):
    pytest.importorskip("bs4")
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))])
    transport = httpx.MockTransport(lambda request: httpx.Response(200, text="<html><nav>Nav</nav><h1>Engineer</h1><p>Required Python</p></html>"))
    import career_intelligence.services.job_source as module
    monkeypatch.setattr(module.httpx, "Client", partial(httpx.Client, transport=transport))
    text = fetch_job_text("https://public.example/job")
    assert "Engineer" in text and "Required Python" in text and "Nav" not in text
