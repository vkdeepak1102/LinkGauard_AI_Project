from sqlalchemy import Column, String, DateTime, Float, Text, UUID
from sqlalchemy.sql import func
import uuid
from app.db.base import Base

class URLScan(Base):
    __tablename__ = "url_scans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(Text, nullable=False)
    verdict = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    scanned_at = Column(DateTime(timezone=True), server_default=func.now())