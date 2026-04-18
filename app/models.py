from pydantic import BaseModel


class ScanRequestMeta(BaseModel):
    source: str = "upload"


class Finding(BaseModel):
    id: str
    title: str
    severity: str
    weight: int
    description: str
    recommendation: str
    evidence: str


class ScanSummary(BaseModel):
    high: int
    medium: int
    low: int
    total: int


class ScanReport(BaseModel):
    file_name: str
    scanned_at: str
    score: int
    risk_level: str
    summary: ScanSummary
    findings: list[Finding]
    suggested_router_rules: list[str]
