"""Manual or URL based job description intake with conservative URL policy."""
import ipaddress
import socket
from urllib.parse import urljoin, urlparse
import httpx
from career_intelligence.schemas import JobAnalysis, JobRequirement


class JobSourceError(ValueError):
    pass


def _validate_public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise JobSourceError("Only public HTTPS job URLs are accepted.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
        if any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):
            raise JobSourceError("URL resolves to a non-public address.")
    except socket.gaierror as exc:
        raise JobSourceError("Could not resolve job URL host.") from exc


def fetch_job_text(url: str, timeout: float = 15, max_bytes: int = 1_000_000) -> str:
    try:
        current_url = url
        for _ in range(4):
            _validate_public_url(current_url)
            # Resolve once and pin the public address in the request URL to reduce DNS rebinding risk.
            parsed = urlparse(current_url)
            addresses = sorted({row[4][0] for row in socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)})
            public_address = next((address for address in addresses if ipaddress.ip_address(address).is_global), None)
            if public_address is None:
                raise JobSourceError("URL does not resolve to a public address.")
            request_url = current_url.replace(parsed.hostname, public_address, 1)
            headers = {"Host": parsed.hostname, "User-Agent": "CareerIntelligence/0.1"}
            with httpx.Client(timeout=timeout, follow_redirects=False, headers=headers, verify=True) as client:
                response = client.get(request_url)
            if response.is_redirect:
                location = response.headers.get("location")
                if not location:
                    raise JobSourceError("Job page returned an invalid redirect.")
                current_url = urljoin(current_url, location)
                continue
            response.raise_for_status()
            if len(response.content) > max_bytes:
                raise JobSourceError("Job page exceeds the response size limit.")
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup(["script", "style", "noscript", "nav", "footer"]):
                tag.decompose()
            text = "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())
            if not text:
                raise JobSourceError("No readable job description found on the page.")
            return text
        raise JobSourceError("Job posting redirected too many times.")
    except JobSourceError:
        raise
    except Exception as exc:
        raise JobSourceError(f"Could not extract job description: {exc}") from exc


def analyze_job(text: str, source_url: str | None = None, max_chars: int = 100_000) -> JobAnalysis:
    text = text.strip()
    if not text or len(text) > max_chars:
        raise JobSourceError("Job description is empty or exceeds the configured limit.")
    lines = [line.strip(" •-*\t") for line in text.splitlines() if line.strip()]
    title = lines[0][:160] if lines else None
    requirements = []
    responsibilities = []
    experience = []
    mandatory = ("required", "must have", "minimum", "need to", "essential")
    preferred = ("preferred", "nice to have", "bonus", "ideally")
    for line in lines:
        low = line.lower()
        priority = "required" if any(x in low for x in mandatory) else "preferred" if any(x in low for x in preferred) else "unspecified"
        category = "experience" if any(x in low for x in ("years", "experience")) else "responsibility" if any(x in low for x in ("responsible", "you will", "responsibilities")) else "qualification"
        if any(x in low for x in ("required", "preferred", "experience", "skill", "degree", "you will", "responsibil", "years", "must have")):
            requirements.append(JobRequirement(text=line, category=category, priority=priority))
        if "years" in low or "experience" in low:
            experience.append(line)
        if any(x in low for x in ("you will", "responsible", "responsibil")):
            responsibilities.append(line)
    technical = []
    for skill in ("Python", "Java", "JavaScript", "TypeScript", "SQL", "AWS", "Azure", "GCP", "Docker", "Kubernetes", "React", "Django", "FastAPI", "machine learning", "LLM", "CrewAI"):
        if skill.lower() in text.lower():
            technical.append(skill)
    source_data = {"title": title, "requirements": requirements, "technical_skills": technical,
                   "experience_requirements": experience, "responsibilities": responsibilities}
    if source_url:
        source_data["source_url"] = source_url
    return JobAnalysis(**source_data)
