from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "index.html"

app = FastAPI(title="Grievance Routing API", version="0.1.0")


class GrievanceRequest(BaseModel):
    subject: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    location: str | None = Field(default=None, max_length=120)


class RoutingResponse(BaseModel):
    category: str
    urgency: str
    target_queue: str
    sla_hours: int
    confidence: float


@app.get("/")
def serve_index() -> FileResponse:
    if not INDEX_FILE.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(INDEX_FILE)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/grievances/route", response_model=RoutingResponse)
def route_grievance(payload: GrievanceRequest) -> RoutingResponse:
    text = f"{payload.subject} {payload.description}".lower()

    if any(word in text for word in ["billing", "payment", "refund", "invoice", "overcharge"]):
        return RoutingResponse(
            category="billing",
            urgency="high" if "refund" in text or "overcharge" in text else "medium",
            target_queue="billing_support",
            sla_hours=24,
            confidence=0.82,
        )

    if any(word in text for word in ["outage", "down", "error", "bug", "login", "portal"]):
        return RoutingResponse(
            category="technical_issue",
            urgency="high" if "outage" in text or "down" in text else "medium",
            target_queue="technical_triage",
            sla_hours=12,
            confidence=0.80,
        )

    return RoutingResponse(
        category="general_grievance",
        urgency="medium",
        target_queue="general_triage",
        sla_hours=48,
        confidence=0.60,
    )app
