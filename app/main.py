"""Mock E-Commerce Fraud Detection Ingestion API."""

from __future__ import annotations

import logging
import os
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import Depends, FastAPI, Header, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("fraud_ingestion")

app = FastAPI(
    title="E-Commerce Fraud Detection Ingestion API",
    description="Mock REST API for the Communication Protocol UAS project.",
    version="1.0.0",
)

STORE_LOCK = threading.RLock()
JOBS: dict[str, "JobRecord"] = {}
CLEAN_DATASET: list["CleanDatasetRecord"] = []


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_request_id() -> str:
    return str(uuid.uuid4())


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", new_request_id())


def normalize_request_id(value: str | None) -> str:
    if value is None or not value.strip():
        return new_request_id()
    return value.strip().replace("\r", "").replace("\n", "")[:128]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Transaction(StrictModel):
    tx_id: str = Field(min_length=1, max_length=64)
    user_id: str = Field(min_length=1, max_length=64)
    merchant_id: str = Field(min_length=1, max_length=64)
    amount: float = Field(ge=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    transaction_time: datetime
    device_id: str = Field(min_length=1, max_length=128)
    ip_address: IPvAnyAddress


class TransactionBatch(StrictModel):
    source: str = Field(min_length=1, max_length=128)
    batch_id: str = Field(min_length=1, max_length=64)
    transactions: list[Transaction] = Field(min_length=1, max_length=1000)


class ProcessingStatistics(BaseModel):
    received: int = Field(ge=0)
    valid: int = Field(ge=0)
    quarantined: int = Field(ge=0)
    duplicates: int = Field(ge=0)


class JobRecord(BaseModel):
    job_id: str
    batch_id: str
    source: str
    status: Literal["completed"]
    created_at: datetime
    statistics: ProcessingStatistics


class CleanDatasetRecord(Transaction):
    source: str
    batch_id: str
    ingested_at: datetime


class QuarantineRecord(BaseModel):
    tx_id: str
    reason: Literal[
        "INVALID_SCHEMA", "DUPLICATE_TRANSACTION", "INVALID_CURRENCY"
    ]
    raw_record: dict[str, Any]
    quarantined_at: datetime


class IngestResponse(BaseModel):
    success: Literal[True]
    request_id: str
    job_id: str
    batch_id: str
    status: Literal["accepted"]
    message: str


class JobStatusResponse(BaseModel):
    success: Literal[True]
    request_id: str
    job_id: str
    batch_id: str
    source: str
    status: Literal["completed"]
    created_at: datetime
    statistics: ProcessingStatistics


class CleanDatasetResponse(BaseModel):
    success: Literal[True]
    request_id: str
    total_records: int
    records: list[CleanDatasetRecord]


class QuarantineDatasetResponse(BaseModel):
    success: Literal[True]
    request_id: str
    total_records: int
    records: list[QuarantineRecord]


class DeleteResponse(BaseModel):
    success: Literal[True]
    request_id: str
    tx_id: str
    message: str


QUARANTINE_DATASET: list[QuarantineRecord] = [
    QuarantineRecord(
        tx_id="QTX-9001",
        reason="INVALID_CURRENCY",
        raw_record={
            "tx_id": "QTX-9001",
            "user_id": "SYNTH-USR-01",
            "merchant_id": "SYNTH-MRC-01",
            "amount": 125000.0,
            "currency": "XYZ1",
            "transaction_time": "2026-07-09T08:00:00Z",
            "device_id": "SYNTH-DEVICE-01",
            "ip_address": "192.0.2.41",
        },
        quarantined_at=utc_now(),
    ),
    QuarantineRecord(
        tx_id="QTX-9002",
        reason="INVALID_SCHEMA",
        raw_record={
            "tx_id": "QTX-9002",
            "merchant_id": "SYNTH-MRC-02",
            "amount": "not-a-number",
            "currency": "IDR",
        },
        quarantined_at=utc_now(),
    ),
]


class ApiError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def error_payload(
    request: Request,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": get_request_id(request),
    }
    if details is not None:
        error["details"] = details
    return {"success": False, "error": error}


def internal_error_response(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled application error request_id=%s path=%s",
        get_request_id(request),
        request.url.path,
        exc_info=exc,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_payload(
            request,
            "INTERNAL_SERVER_ERROR",
            "An unexpected internal server error occurred",
        ),
    )


@app.middleware("http")
async def observability_middleware(request: Request, call_next: Any) -> JSONResponse:
    request.state.request_id = normalize_request_id(
        request.headers.get("X-Request-ID")
    )
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:  # Ensures unexpected failures retain trace headers.
        response = internal_error_response(request, exc)

    duration_ms = (time.perf_counter() - started) * 1000
    response.headers["X-Request-ID"] = get_request_id(request)
    response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
    logger.info(
        "timestamp=%s request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
        utc_now().isoformat(),
        get_request_id(request),
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(request, exc.code, exc.message),
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    details = [
        {
            "location": [str(part) for part in item.get("loc", ())],
            "message": item.get("msg", "Invalid value"),
            "type": item.get("type", "validation_error"),
        }
        for item in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=jsonable_encoder(
            error_payload(
                request,
                "VALIDATION_ERROR",
                "Request validation failed",
                details,
            )
        ),
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return internal_error_response(request, exc)


def require_api_key(
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    expected_key = os.getenv("API_KEY", "secret-key-123")
    if x_api_key is None or x_api_key != expected_key:
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            "UNAUTHORIZED",
            "Missing or invalid API key",
        )


@app.post(
    "/api/v1/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_ingestion_batch(
    batch: TransactionBatch,
    request: Request,
    _: None = Depends(require_api_key),
) -> IngestResponse:
    job_id = f"JOB-{uuid.uuid4().hex[:12].upper()}"
    ingested_at = utc_now()
    valid_count = 0
    duplicate_count = 0

    with STORE_LOCK:
        known_tx_ids = {record.tx_id for record in CLEAN_DATASET}
        known_tx_ids.update(record.tx_id for record in QUARANTINE_DATASET)

        for transaction in batch.transactions:
            if transaction.tx_id in known_tx_ids:
                duplicate_count += 1
                QUARANTINE_DATASET.append(
                    QuarantineRecord(
                        tx_id=transaction.tx_id,
                        reason="DUPLICATE_TRANSACTION",
                        raw_record=transaction.model_dump(mode="json"),
                        quarantined_at=ingested_at,
                    )
                )
                continue

            CLEAN_DATASET.append(
                CleanDatasetRecord(
                    **transaction.model_dump(),
                    source=batch.source,
                    batch_id=batch.batch_id,
                    ingested_at=ingested_at,
                )
            )
            known_tx_ids.add(transaction.tx_id)
            valid_count += 1

        statistics = ProcessingStatistics(
            received=len(batch.transactions),
            valid=valid_count,
            quarantined=duplicate_count,
            duplicates=duplicate_count,
        )
        JOBS[job_id] = JobRecord(
            job_id=job_id,
            batch_id=batch.batch_id,
            source=batch.source,
            status="completed",
            created_at=ingested_at,
            statistics=statistics,
        )

    return IngestResponse(
        success=True,
        request_id=get_request_id(request),
        job_id=job_id,
        batch_id=batch.batch_id,
        status="accepted",
        message="Transaction batch accepted for processing",
    )


@app.get(
    "/api/v1/ingest/status/{job_id}",
    response_model=JobStatusResponse,
)
def check_ingestion_status(
    job_id: str,
    request: Request,
    _: None = Depends(require_api_key),
) -> JobStatusResponse:
    with STORE_LOCK:
        job = JOBS.get(job_id)
    if job is None:
        raise ApiError(
            status.HTTP_404_NOT_FOUND,
            "JOB_NOT_FOUND",
            f"Job ID '{job_id}' was not found",
        )
    return JobStatusResponse(
        success=True,
        request_id=get_request_id(request),
        **job.model_dump(),
    )


@app.get("/api/v1/datasets", response_model=CleanDatasetResponse)
def list_clean_datasets(
    request: Request,
    _: None = Depends(require_api_key),
) -> CleanDatasetResponse:
    with STORE_LOCK:
        records = [record.model_copy(deep=True) for record in CLEAN_DATASET]
    return CleanDatasetResponse(
        success=True,
        request_id=get_request_id(request),
        total_records=len(records),
        records=records,
    )


@app.get(
    "/api/v1/datasets/quarantine",
    response_model=QuarantineDatasetResponse,
)
def list_quarantine_dataset(
    request: Request,
    _: None = Depends(require_api_key),
) -> QuarantineDatasetResponse:
    with STORE_LOCK:
        records = [record.model_copy(deep=True) for record in QUARANTINE_DATASET]
    return QuarantineDatasetResponse(
        success=True,
        request_id=get_request_id(request),
        total_records=len(records),
        records=records,
    )


@app.delete(
    "/api/v1/datasets/quarantine/{tx_id}",
    response_model=DeleteResponse,
)
def delete_quarantine_transaction(
    tx_id: str,
    request: Request,
    _: None = Depends(require_api_key),
) -> DeleteResponse:
    with STORE_LOCK:
        record_index = next(
            (
                index
                for index, record in enumerate(QUARANTINE_DATASET)
                if record.tx_id == tx_id
            ),
            None,
        )
        if record_index is None:
            raise ApiError(
                status.HTTP_404_NOT_FOUND,
                "QUARANTINE_RECORD_NOT_FOUND",
                f"Quarantine transaction ID '{tx_id}' was not found",
            )
        QUARANTINE_DATASET.pop(record_index)

    return DeleteResponse(
        success=True,
        request_id=get_request_id(request),
        tx_id=tx_id,
        message="Quarantine transaction deleted",
    )
