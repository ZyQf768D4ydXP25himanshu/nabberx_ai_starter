from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import select
from pathlib import Path

from .config import settings
from .database import Base, engine, get_db
from .models import SoftwareProduct, CaseReport
from .schemas import AdvisorRequest, DiagnosticRequest, ProductOut
from .catalogue import seed_catalogue
from .services import rank_for_advisor, find_products, product_dict
from .ai import ask_ai

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    from .database import SessionLocal
    db = SessionLocal()
    try:
        seed_catalogue(db)
    finally:
        db.close()
    yield

app = FastAPI(title="Nabberx AI Software Intelligence", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Nabberx AI Software Intelligence"}

@app.get("/api/software", response_model=list[ProductOut])
def list_software(category: str = Query(default=""), q: str = Query(default=""), db: Session = Depends(get_db)):
    if category or q:
        products = find_products(db, category=category, query=q, limit=30)
    else:
        products = db.scalars(select(SoftwareProduct).limit(30)).all()
    return products

@app.post("/api/advisor")
def advisor(req: AdvisorRequest, db: Session = Depends(get_db)):
    data = req.model_dump()
    candidates = rank_for_advisor(db, data)
    if not candidates:
        raise HTTPException(status_code=404, detail="No catalogue matches found. Add verified products or broaden the requirements.")
    ai_result = ask_ai(
        "You are Nabberx's software selection analyst. Assess the supplied business requirements and catalogue candidates. "
        "Only use facts present in candidate records. Treat match scores as preliminary, not objective truth. "
        "Explain trade-offs, missing information and vendor validation questions. Return JSON with keys: "
        "summary, recommendations (array of objects with product_id, product_name, fit, reasons, caveats, questions_to_ask_vendor), "
        "missing_information, disclaimer.",
        {"requirements": data, "catalogue_candidates": candidates}
    )
    if ai_result is None:
        ai_result = {
            "summary": "These are preliminary catalogue matches based on the submitted requirements. Validate features, licensing, integrations and total cost with each vendor.",
            "recommendations": [
                {"product_id": x["product"]["id"], "product_name": x["product"]["name"],
                 "fit": "Potential match" if x["preliminary_match_score"] >= 50 else "Needs further assessment",
                 "reasons": x["matched_terms"] or ["Category or description relevance"],
                 "caveats": [x["product"]["limitations"]],
                 "questions_to_ask_vendor": ["Can the required workflows be demonstrated?", "What is the full implementation and recurring cost?"]}
                for x in candidates
            ],
            "missing_information": ["Required integrations", "Must-have workflows", "Data residency and security requirements"],
            "disclaimer": "Preliminary guidance only. No vendor suitability, pricing or implementation outcome is guaranteed."
        }
    report = {"mode": "software_selection", "requirements": data, "catalogue_matches": candidates, "analysis": ai_result}
    record = CaseReport(case_type="software_selection", input_summary=data, report=report)
    db.add(record); db.commit(); db.refresh(record)
    return {"case_id": record.id, **report}

@app.post("/api/diagnostics")
def diagnostics(req: DiagnosticRequest, db: Session = Depends(get_db)):
    data = req.model_dump()
    ai_result = ask_ai(
        "You are Nabberx's cautious enterprise software troubleshooting assistant. Diagnose from user-provided evidence only. "
        "Never claim a root cause is confirmed without evidence. Do not ask for passwords, tokens, personal data or secrets. "
        "Do not recommend destructive commands, disabling security controls, or production changes. "
        "Return JSON with keys: issue_summary, probable_causes (array of objects with cause, rationale, confidence_low_medium_high, evidence_needed), "
        "safe_checks (array of objects with step, expected_observation, caution), escalation_group, severity_suggestion, "
        "information_to_collect, human_review_required, disclaimer.",
        data
    )
    if ai_result is None:
        ai_result = {
            "issue_summary": f"Reported issue affecting {req.software_name}: {req.symptoms}",
            "probable_causes": [
                {"cause": "Connectivity or service availability", "rationale": "The supplied information is insufficient to isolate the fault.",
                 "confidence_low_medium_high": "low", "evidence_needed": ["Service status", "Affected user count", "Relevant sanitized error and timestamps"]},
                {"cause": "Client configuration or authentication", "rationale": "This is a common diagnostic area, but it is not confirmed.",
                 "confidence_low_medium_high": "low", "evidence_needed": ["Recent configuration changes", "Whether another approved client is affected"]}
            ],
            "safe_checks": [
                {"step": "Confirm whether the issue affects one user, multiple users or all users.", "expected_observation": "Establishes incident scope.", "caution": "Do not share user passwords or authentication tokens."},
                {"step": "Check the vendor's official service-health page and internal change notices.", "expected_observation": "Identifies a possible wider service incident.", "caution": "Use an authorized administrator account only where required."},
                {"step": "Record the exact error text, timestamp, application version and recent changes.", "expected_observation": "Creates evidence for support analysis.", "caution": "Remove names, email addresses, tokens and other sensitive data."}
            ],
            "escalation_group": "Application Support / Service Desk (confirm with internal routing matrix)",
            "severity_suggestion": "Unclassified — assess business impact and urgency using the organization's incident policy.",
            "information_to_collect": ["Exact sanitized error", "Start time and timezone", "Number of affected users", "Recent changes", "Business service affected"],
            "human_review_required": True,
            "disclaimer": "Initial triage only. Causes are hypotheses, not confirmed findings. Follow your organization's approved change and incident procedures."
        }
    report = {"mode": "troubleshooting", "case": data, "analysis": ai_result}
    record = CaseReport(case_type="troubleshooting", input_summary=data, report=report)
    db.add(record); db.commit(); db.refresh(record)
    return {"case_id": record.id, **report}

static_dir = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def home():
    return FileResponse(static_dir / "index.html")
