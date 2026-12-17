from datetime import date
from typing import Literal
from urllib.parse import urlparse
from pydantic import BaseModel, Field, model_validator

Scheme = Literal["2019", "2024"]
Mode = Literal["verified", "demo", "reference", "research"]

class Document(BaseModel):
    id: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    version: str = Field(pattern=r"^[a-zA-Z0-9_.-]+$")
    title: str = Field(min_length=1)
    path: str
    source_url: str | None = None
    status: Literal["verified", "unverified", "demo", "reference", "research"]
    scheme: Scheme | Literal["all"]
    semester: int | None = Field(default=None, ge=1, le=8)
    effective_from: date
    effective_to: date | None = None
    sha256: str | None = Field(default=None, pattern=r"^[0-9a-fA-F]{64}$")
    reviewed_by: str | None = None

    @model_validator(mode="after")
    def validate_metadata(self):
        if self.effective_to and self.effective_to <= self.effective_from:
            raise ValueError("effective_to is exclusive and must follow effective_from")
        if self.source_url:
            url=urlparse(self.source_url)
            if url.scheme!="https" or not url.hostname or url.username or url.password or url.port not in (None,443):
                raise ValueError("Source URL must be HTTPS without credentials or nonstandard port")
        if self.status in {"verified", "reference"}:
            url = urlparse(self.source_url or "")
            if url.scheme != "https" or not url.hostname or not (
                url.hostname == "ktu.edu.in" or url.hostname.endswith(".ktu.edu.in")
            ):
                raise ValueError("Verified source requires official ktu.edu.in HTTPS URL")
            if self.status == "verified" and (not self.reviewed_by or not self.reviewed_by.strip() or not self.sha256):
                raise ValueError("Verified source requires reviewer and checksum")
        if self.status == "reference" and (not self.reviewed_by or self.effective_to is None or (self.effective_to-self.effective_from).days != 1):
            raise ValueError("Reference notes require attribution and one-day snapshot scope")
        if self.status == "research":
            url = urlparse(self.source_url or "")
            if url.scheme != "https" or url.hostname not in {"gecskp.ac.in","me.cet.ac.in","sist.ac.in"} or not self.sha256 or not self.reviewed_by:
                raise ValueError("Research snapshot requires approved mirror, attribution and checksum")
            if self.effective_to is None or (self.effective_to-self.effective_from).days != 1:
                raise ValueError("Research scope is a one-day observation snapshot, not legal applicability")
        return self

    @property
    def key(self):
        return f"{self.id}@{self.version}"

class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    scheme: Scheme
    semester: int | None = Field(default=None, ge=1, le=8)
    as_of: date = Field(default_factory=date.today)
    mode: Mode = "verified"

    @model_validator(mode="after")
    def nonblank(self):
        self.question = self.question.strip()
        if len(self.question) < 3:
            raise ValueError("Question too short")
        return self

class Chunk(BaseModel):
    id: str
    document: Document
    page: int
    ordinal: int
    text: str

class Citation(BaseModel):
    chunk_id: str
    document_id: str
    version: str
    title: str
    page: int
    source_url: str | None
    quote: str

class Claim(BaseModel):
    text: str
    citation: Citation

class Answer(BaseModel):
    status: Literal["answered", "abstained"]
    claims: list[Claim] = Field(default_factory=list)
    reason: str | None = None
    mode: Mode
    retrieved: list[str] = Field(default_factory=list)
    attempts: int = 0
    latency_ms: float = 0
    method: str | None = None
