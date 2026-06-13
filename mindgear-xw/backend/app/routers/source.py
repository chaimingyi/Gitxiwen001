from __future__ import annotations

from fastapi import APIRouter, UploadFile

from app.models import SourceAnalysis, SourceAnalysisRequest, SourceParseRequest, SourceParseResponse
from app.services.analysis import analyze_source
from app.services.source_parser import parse_source_request, parse_uploaded_file


router = APIRouter()


@router.post("/parse", response_model=SourceParseResponse)
async def parse_source(payload: SourceParseRequest) -> SourceParseResponse:
    return await parse_source_request(payload)


@router.post("/parse-file", response_model=SourceParseResponse)
async def parse_file(file: UploadFile) -> SourceParseResponse:
    return await parse_uploaded_file(file)


@router.post("/analyze", response_model=SourceAnalysis)
async def analyze(payload: SourceAnalysisRequest) -> SourceAnalysis:
    return await analyze_source(payload)
