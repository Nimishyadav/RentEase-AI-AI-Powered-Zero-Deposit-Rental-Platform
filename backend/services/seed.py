"""Idempotent local demo data initialization."""
from sqlalchemy.orm import Session
from ..models import User, Property, RentalAgreement, PaymentRecord, MoveOutRequest

SAMPLE_PROPERTIES = [
    dict(title="The Azure Loft", location="Indiranagar, Bengaluru", bedrooms=2, rent=32000, property_type="Apartment", amenities="Balcony, Gym, Metro nearby", description="A sunlit modern loft with an open-plan living area, warm oak finishes and a leafy balcony just a short walk from Indiranagar Metro.", image_url="https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85"),
    dict(title="Palm Court Residence", location="Koramangala, Bengaluru", bedrooms=1, rent=24000, property_type="Studio", amenities="Furnished, Co-working lounge, Security", description="Thoughtfully furnished studio in a quiet, secure community near Koramangala's cafes, coworking spaces and parks.", image_url="https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=85"),
    dict(title="Whitefield Garden Flat", location="Whitefield, Bengaluru", bedrooms=3, rent=42000, property_type="Apartment", amenities="Garden, Parking, Pool", description="Roomy family apartment with garden views, generous storage and access to a pool, close to the Whitefield business district.", image_url="https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=1000&q=85"),
    dict(title="Cedar House", location="Jubilee Hills, Hyderabad", bedrooms=2, rent=36000, property_type="Independent home", amenities="Terrace, Pet friendly, Parking", description="An airy independent home with a private terrace and flexible pet policy in a leafy Jubilee Hills lane.", image_url="https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1000&q=85"),
    dict(title="Lakeview Nook", location="Powai, Mumbai", bedrooms=1, rent=39000, property_type="Apartment", amenities="Lake view, Gym, 24/7 security", description="Compact, bright apartment with calming lake views, modern amenities and easy access to Powai's cafés and transit.", image_url="https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=1000&q=85"),
    dict(title="The Paperbark", location="Hinjewadi, Pune", bedrooms=2, rent=27000, property_type="Apartment", amenities="Balcony, Clubhouse, Parking", description="A breezy two-bedroom home with a long balcony and clubhouse access, well placed for Hinjewadi's tech campuses.", image_url="https://images.unsplash.com/photo-1600607687644-c7171b42498f?auto=format&fit=crop&w=1000&q=85"),
    dict(title="The Neem Residence", location="Greater Kailash, New Delhi", bedrooms=2, rent=28500, property_type="Apartment", amenities="Balcony, Lift, Metro nearby", description="A bright, well-kept two-bedroom home in a quiet South Delhi neighborhood, with a balcony and convenient access to local markets and metro links.", image_url="https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85"),
]

def seed_database(db: Session) -> None:
    if db.query(User).count() == 0:
        db.add_all([User(id=1, name="Aarav Mehta", email="aarav@example.com", role="tenant"), User(id=2, name="Priya Sharma", email="priya@example.com", role="landlord"), User(id=3, name="Demo Landlord", email="landlord@example.com", role="landlord")])
        db.flush()
    existing_titles = {title for (title,) in db.query(Property.title).all()}
    missing = [p for p in SAMPLE_PROPERTIES if p["title"] not in existing_titles]
    if missing:
        db.add_all([Property(**p, landlord_id=3) for p in missing])
        db.flush()
    if db.query(RentalAgreement).count() == 0:
        agreement = RentalAgreement(tenant_id=1, property_id=1, monthly_rent=32000, monthly_contribution=1000, duration_months=6, refund_rate=0.5, start_date="2026-01-01", end_date="2026-07-01", status="Active")
        db.add(agreement)
        db.flush()
        for month in range(1, 5):
            db.add(PaymentRecord(agreement_id=agreement.id, amount=33000, kind="Rent + contribution", status="Simulated · paid", created_at=__import__("datetime").datetime(2026, month, 1)))
    if db.query(MoveOutRequest).count() == 0:
        db.add(MoveOutRequest(agreement_id=1, requested_date="2026-07-01", status="Inspection pending"))
    db.commit()


