from __future__ import annotations

import re
from dataclasses import dataclass
from uuid import uuid4

from fastapi import UploadFile

from app.models import ParseStatus, SourceParseRequest, SourceParseResponse, SourceType


async def parse_source_request(payload: SourceParseRequest) -> SourceParseResponse:
    if payload.source_type == SourceType.paste:
        cleaned = clean_source_text(payload.text or "")
        return build_response(
            SourceType.paste,
            cleaned.title or "Pasted Source",
            cleaned.body,
            {"removed_metadata": cleaned.removed_metadata},
        )

    if payload.source_type == SourceType.url:
        if not payload.url:
            return build_failed_response(SourceType.url, "Missing URL.")
        return await parse_public_url(payload.url)

    return build_failed_response(payload.source_type, "Use /parse-file for uploaded files.")


async def parse_uploaded_file(file: UploadFile) -> SourceParseResponse:
    file_name = file.filename or "uploaded_source"
    data = await file.read()
    suffix = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""

    try:
        if suffix == "pdf":
            cleaned = clean_source_text(parse_pdf(data))
            return build_response(
                SourceType.pdf,
                cleaned.title or file_name,
                cleaned.body,
                {"file_name": file_name, "removed_metadata": cleaned.removed_metadata},
            )
        if suffix == "docx":
            cleaned = clean_source_text(parse_docx(data))
            return build_response(
                SourceType.docx,
                cleaned.title or file_name,
                cleaned.body,
                {"file_name": file_name, "removed_metadata": cleaned.removed_metadata},
            )
    except Exception as exc:
        return build_failed_response(SourceType.pdf if suffix == "pdf" else SourceType.docx, str(exc), file_name)

    return build_failed_response(SourceType.paste, "Unsupported file type.", file_name)


async def parse_public_url(url: str) -> SourceParseResponse:
    try:
        import httpx
        import trafilatura

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(url)
            response.raise_for_status()
        extracted = trafilatura.extract(response.text, include_comments=False, include_tables=False) or ""
        cleaned = clean_source_text(extracted)
        title = url
        return build_response(SourceType.url, cleaned.title or title, cleaned.body, {"url": url, "removed_metadata": cleaned.removed_metadata})
    except Exception as exc:
        return build_failed_response(SourceType.url, str(exc), url)


def parse_pdf(data: bytes) -> str:
    import fitz

    doc = fitz.open(stream=data, filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    return normalize_text("\n".join(pages))


def parse_docx(data: bytes) -> str:
    import io

    from docx import Document

    document = Document(io.BytesIO(data))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    return normalize_text("\n".join(paragraphs))


def normalize_text(text: str) -> str:
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


@dataclass
class SourceCleanResult:
    title: str
    body: str
    removed_metadata: list[str]


def clean_source_text(text: str) -> SourceCleanResult:
    lines = [line.strip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n") if line.strip()]
    removed: list[str] = []
    title = ""

    if lines and looks_like_title(lines[0]):
        title = strip_word_count(lines.pop(0), removed)

    cleaned_lines = []
    for line in lines:
        cleaned = strip_word_count(line, removed)
        if is_metadata_line(cleaned):
            removed.append(cleaned)
            continue
        cleaned_lines.append(cleaned)

    body = normalize_text("\n".join(cleaned_lines))
    return SourceCleanResult(title=title, body=body, removed_metadata=removed)


def looks_like_title(line: str) -> bool:
    words = line.split()
    if len(words) > 16:
        return False
    if re.search(r"\b(approx\.?|words?|reading time|grade|level)\b", line, flags=re.IGNORECASE):
        return True
    return not re.search(r"[.!?]$", line)


def strip_word_count(line: str, removed: list[str]) -> str:
    patterns = [
        r"\(?\bApprox\.?\s*[:.]?\s*\d{2,5}\s*words?\)?",
        r"\(?\bapproximately\s+\d{2,5}\s*words?\)?",
        r"\(?\b\d{2,5}\s*words?\)?",
    ]
    cleaned = line
    for pattern in patterns:
        matches = re.findall(pattern, cleaned, flags=re.IGNORECASE)
        removed.extend(match.strip() for match in matches)
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip(" -:|")


def is_metadata_line(line: str) -> bool:
    if not line:
        return True
    return bool(
        re.fullmatch(r"\(?\s*(approx\.?|approximately)?\s*\d{2,5}\s*words?\s*\)?", line, flags=re.IGNORECASE)
        or re.fullmatch(r"(grade|level)\s*[:\-]?\s*\d+.*", line, flags=re.IGNORECASE)
    )


def build_response(
    source_type: SourceType,
    title: str,
    text: str,
    metadata: dict | None = None,
) -> SourceParseResponse:
    status = ParseStatus.success if len(text) > 100 else ParseStatus.partial
    message = "" if status == ParseStatus.success else "Source text is short. Paste text manually if extraction missed content."
    return SourceParseResponse(
        source_id=f"source_{uuid4().hex[:12]}",
        source_type=source_type,
        title=title,
        extracted_text=text,
        parse_status=status,
        message=message,
        metadata=metadata or {},
    )


def build_failed_response(source_type: SourceType, message: str, title: str = "Unreadable Source") -> SourceParseResponse:
    return SourceParseResponse(
        source_id=f"source_{uuid4().hex[:12]}",
        source_type=source_type,
        title=title,
        extracted_text="",
        parse_status=ParseStatus.failed,
        message=f"I could not read this source clearly. Please paste the text instead. Error: {message}",
        metadata={},
    )
