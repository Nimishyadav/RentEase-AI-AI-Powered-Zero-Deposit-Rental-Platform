"""REST API routes for the educational rental simulation."""
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from ..database import get_db, init_database
from ..models import Property, RentalAgreement, PaymentRecord, UploadedDocument, MoveOutRequest, DamageReport, ChatHistory
from ..schemas import CalculatorInput, PropertyInput, PropertyOut, MoveOutInput, DamageInput
from ..services.calculator import calculate_rental
from ..services.seed import seed_database
from ai.document_processor import process_pdf
from ai.rag_pipeline import answer_question

router = APIRouter(prefix="/api", tags=["RentEase"])
MAX_PDF_BYTES = 10 * 1024 * 1024

@router.get("/health")
def health(): return {"status": "ok", "app": "RentEase AI", "mode": "educational simulation"}

@router.post("/seed")
def seed(db: Session = Depends(get_db)):
    seed_database(db); return {"status": "seeded"}

@router.get("/properties", response_model=list[PropertyOut])
def properties(search: str | None = None, city: str | None = None, bedrooms: int | None = None, max_rent: float | None = None, db: Session = Depends(get_db)):
    init_database()
    q = db.query(Property).filter(Property.available.is_(True))
    if search: q = q.filter((Property.title.ilike(f"%{search}%")) | (Property.location.ilike(f"%{search}%")) | (Property.description.ilike(f"%{search}%")))
    if city: q = q.filter(Property.location.ilike(f"%{city}%"))
    if bedrooms is not None: q = q.filter(Property.bedrooms >= bedrooms)
    if max_rent is not None: q = q.filter(Property.rent <= max_rent)
    return q.order_by(Property.rent).all()

@router.post("/properties", response_model=PropertyOut, status_code=201)
def create_property(payload: PropertyInput, db: Session = Depends(get_db)):
    item = Property(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@router.get("/properties/{property_id}", response_model=PropertyOut)
def property_detail(property_id: int, db: Session = Depends(get_db)):
    item = db.get(Property, property_id)
    if not item: raise HTTPException(404, "Property not found")
    return item

@router.post("/calculator")
def calculator(payload: CalculatorInput):
    try: return calculate_rental(**payload.model_dump())
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc

@router.get("/tenant/dashboard")
def tenant_dashboard(db: Session = Depends(get_db)):
    agreement = db.query(RentalAgreement).first()
    if not agreement: raise HTTPException(404, "No demo rental agreement is available")
    calc = calculate_rental(agreement.monthly_rent, agreement.monthly_contribution, agreement.duration_months, agreement.refund_rate)
    return {"profile": {"name": "Aarav Mehta", "email": "aarav@example.com", "role": "Tenant"}, "agreement": {"id": agreement.id, "property": agreement.property.title, "location": agreement.property.location, "start_date": agreement.start_date, "end_date": agreement.end_date, "status": agreement.status, **calc}, "payments": [{"amount": p.amount, "kind": p.kind, "status": p.status, "created_at": p.created_at.isoformat()} for p in db.query(PaymentRecord).filter_by(agreement_id=agreement.id).order_by(PaymentRecord.created_at.desc()).all()], "simulation": True}

@router.get("/landlord/dashboard")
def landlord_dashboard(db: Session = Depends(get_db)):
    items = db.query(Property).all(); agreements = db.query(RentalAgreement).all(); moves = db.query(MoveOutRequest).all(); damages = db.query(DamageReport).all()
    return {"profile": {"name": "Priya Sharma", "role": "Landlord"}, "properties": [{"id": p.id, "title": p.title, "location": p.location, "rent": p.rent, "occupied": any(a.property_id == p.id and a.status == "Active" for a in agreements)} for p in items], "active_tenants": len([a for a in agreements if a.status == "Active"]), "move_out_requests": [{"id": m.id, "agreement_id": m.agreement_id, "requested_date": m.requested_date, "status": m.status} for m in moves], "damage_reports": [{"id": d.id, "description": d.description, "estimated_cost": d.estimated_cost, "review_status": d.review_status} for d in damages], "simulation": True}

@router.post("/move-outs", status_code=201)
def create_moveout(payload: MoveOutInput, db: Session = Depends(get_db)):
    if not db.get(RentalAgreement, payload.agreement_id): raise HTTPException(404, "Rental agreement not found")
    item = MoveOutRequest(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return {"id": item.id, "status": item.status, "simulation": True}

@router.post("/damage-reports", status_code=201)
def create_damage(payload: DamageInput, db: Session = Depends(get_db)):
    if not db.get(MoveOutRequest, payload.move_out_id): raise HTTPException(404, "Move-out request not found")
    item = DamageReport(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return {"id": item.id, "review_status": item.review_status, "simulation": True}

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf": raise HTTPException(415, "Upload a PDF file")
    contents = await file.read(MAX_PDF_BYTES + 1)
    if len(contents) > MAX_PDF_BYTES: raise HTTPException(413, "PDF exceeds the 10 MB upload limit")
    try: processed = process_pdf(contents)
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc
    doc = UploadedDocument(filename=Path(file.filename).name, page_count=processed["page_count"], extracted_text=processed["text"])
    db.add(doc); db.commit(); db.refresh(doc)
    from ai.llm_service import is_ai_available
    return {"document_id": doc.id, "filename": doc.filename, "page_count": doc.page_count, "text_preview": doc.extracted_text[:1200], "ai_available": is_ai_available()}

@router.post("/documents/{document_id}/ask")
def ask_document(document_id: int, question: str, db: Session = Depends(get_db)):
    doc = db.get(UploadedDocument, document_id)
    if not doc: raise HTTPException(404, "Document not found")
    return answer_question(question, doc.extracted_text, source_name=doc.filename)

@router.post("/chat")
def chat(question: str, db: Session = Depends(get_db)):
    from ai.rag_pipeline import answer_policy_question
    answer = answer_policy_question(question); db.add(ChatHistory(question=question, answer=answer["answer"])); db.commit(); return answer

@router.post("/ai/property-description")
def generate_description(location: str, bedrooms: int, rent: float, amenities: str = "", property_type: str = "Apartment"):
    from ai.llm_service import generate_property_description
    try: return {"description": generate_property_description(location, bedrooms, rent, amenities, property_type), "ai_generated": True}
    except RuntimeError as exc: raise HTTPException(503, str(exc)) from exc
