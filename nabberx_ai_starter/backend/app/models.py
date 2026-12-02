from datetime import datetime, timezone
from sqlalchemy import String, Text, Integer, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class SoftwareProduct(Base):
    __tablename__ = "software_products"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), index=True)
    vendor: Mapped[str] = mapped_column(String(160), default="")
    category: Mapped[str] = mapped_column(String(80), index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    features: Mapped[list] = mapped_column(JSON, default=list)
    deployment: Mapped[list] = mapped_column(JSON, default=list)
    industries: Mapped[list] = mapped_column(JSON, default=list)
    integrations: Mapped[list] = mapped_column(JSON, default=list)
    pricing_model: Mapped[str] = mapped_column(String(120), default="Contact vendor")
    limitations: Mapped[str] = mapped_column(Text, default="Verify suitability with the vendor.")
    source_url: Mapped[str] = mapped_column(String(500), default="")
    verified_at: Mapped[str] = mapped_column(String(40), default="Not yet verified")

class CaseReport(Base):
    __tablename__ = "case_reports"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    case_type: Mapped[str] = mapped_column(String(40), index=True)
    input_summary: Mapped[dict] = mapped_column(JSON)
    report: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
