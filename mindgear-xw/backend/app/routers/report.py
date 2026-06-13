from __future__ import annotations

from fastapi import APIRouter

from app.models import ParentReport, ParentReportRequest
from app.services.report_builder import build_parent_report


router = APIRouter()


@router.post("/session", response_model=ParentReport)
async def session_report(payload: ParentReportRequest) -> ParentReport:
    return await build_parent_report(payload)
