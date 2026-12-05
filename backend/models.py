"""Relational models for the educational rental simulation."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    role: Mapped[str] = mapped_column(String(20), default="tenant")
    properties: Mapped[list["Property"]] = relationship(back_populates="landlord")

class Property(Base):
    __tablename__ = "properties"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    location: Mapped[str] = mapped_column(String(160))
    bedrooms: Mapped[int] = mapped_column(Integer, default=1)
    rent: Mapped[float] = mapped_column(Float)
    property_type: Mapped[str] = mapped_column(String(50), default="Apartment")
    amenities: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text)
    image_url: Mapped[str] = mapped_column(Text, default="")
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    landlord_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    landlord: Mapped[User | None] = relationship(back_populates="properties")
    agreements: Mapped[list["RentalAgreement"]] = relationship(back_populates="property")

class RentalAgreement(Base):
    __tablename__ = "rental_agreements"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"))
    monthly_rent: Mapped[float] = mapped_column(Float)
    monthly_contribution: Mapped[float] = mapped_column(Float, default=1000)
    duration_months: Mapped[int] = mapped_column(Integer, default=6)
    refund_rate: Mapped[float] = mapped_column(Float, default=0.5)
    start_date: Mapped[str] = mapped_column(String(20), default="2026-01-01")
    end_date: Mapped[str] = mapped_column(String(20), default="2026-07-01")
    status: Mapped[str] = mapped_column(String(30), default="Active")
    property: Mapped[Property] = relationship(back_populates="agreements")

class RentalContribution(Base):
    __tablename__ = "rental_contributions"
    id: Mapped[int] = mapped_column(primary_key=True)
    agreement_id: Mapped[int] = mapped_column(ForeignKey("rental_agreements.id"))
    amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="Simulated")

class PaymentRecord(Base):
    __tablename__ = "payment_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    agreement_id: Mapped[int] = mapped_column(ForeignKey("rental_agreements.id"))
    amount: Mapped[float] = mapped_column(Float)
    kind: Mapped[str] = mapped_column(String(40), default="Simulated rent")
    status: Mapped[str] = mapped_column(String(30), default="Simulated")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    page_count: Mapped[int] = mapped_column(Integer, default=0)
    extracted_text: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class MoveOutRequest(Base):
    __tablename__ = "move_out_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    agreement_id: Mapped[int] = mapped_column(ForeignKey("rental_agreements.id"))
    requested_date: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30), default="Inspection pending")

class DamageReport(Base):
    __tablename__ = "damage_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    move_out_id: Mapped[int] = mapped_column(ForeignKey("move_out_requests.id"))
    description: Mapped[str] = mapped_column(Text)
    estimated_cost: Mapped[float] = mapped_column(Float, default=0)
    review_status: Mapped[str] = mapped_column(String(30), default="Pending review")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
