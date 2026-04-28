from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from app.models.url_scan import URLScan

class URLScanRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_url_scan(self, url: str, verdict: str, confidence: float) -> URLScan:
        scan_record = URLScan(
            url=url,
            verdict=verdict,
            confidence=float(confidence)
        )
        self.db.add(scan_record)
        await self.db.flush()
        return scan_record