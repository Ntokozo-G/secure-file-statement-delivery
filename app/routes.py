import logging
import uuid
from datetime import date, datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import require_api_key
from app.config import SECRET_KEY, TOKEN_EXPIRY_MINUTES, STORAGE_PATH
from app.database import get_db
from app.models import Statement

log = logging.getLogger(__name__)
router = APIRouter()


class LinkRequest(BaseModel):
    customer_id: str
    statement_id: str


def _statement_to_dict(s):
    return {
        "id": s.id,
        "customer_id": s.customer_id,
        "filename": s.original_filename,
        "statement_date": str(s.statement_date),
        "uploaded_at": s.uploaded_at.isoformat(),
    }


@router.post("/upload", status_code=201)
def upload_statement(
    file: UploadFile = File(...),
    customer_id: str = Form(...),
    statement_date: date = Form(...),
    _key: str = Depends(require_api_key),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted") #TODO : not sure if other formats should be accepted , but i think a pdf should do, can always amend later

# use a random name on disk so we never have to worry about filename collisions or dodgy characters in the original name
    stored_name = f"{uuid.uuid4().hex}.pdf"
    customer_dir = STORAGE_PATH / customer_id
    customer_dir.mkdir(parents=True, exist_ok=True)
    dest = customer_dir / stored_name

    data = file.file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    dest.write_bytes(data)

    row = Statement(
        customer_id=customer_id,
        original_filename=file.filename,
        stored_filename=stored_name,
        statement_date=statement_date,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    log.info("Uploaded statement %s for customer %s", row.id, customer_id)
    return _statement_to_dict(row)


@router.get("/statements/{customer_id}")
def list_statements(
    customer_id: str,
    _key: str = Depends(require_api_key),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Statement)
        .filter(Statement.customer_id == customer_id)
        .order_by(Statement.statement_date.desc())
        .all()
    )
    return [_statement_to_dict(r) for r in rows]


@router.post("/generate-link")
def generate_link(
    body: LinkRequest,
    request: Request,
    _key: str = Depends(require_api_key),
    db: Session = Depends(get_db),
):
    stmt = (
        db.query(Statement)
        .filter(Statement.id == body.statement_id, Statement.customer_id == body.customer_id)
        .first()
    )
    if not stmt:
        raise HTTPException(status_code=404, detail="Statement not found")

    token = jwt.encode(
        {
            "sub": stmt.customer_id,
            "sid": stmt.id,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRY_MINUTES),
            # jti prevents the token from being predictable even if someone knows the customer_id + statement_id, making it as random as possible
            "jti": uuid.uuid4().hex,
        },
        SECRET_KEY,
        algorithm="HS256",
    )

    base = str(request.base_url).rstrip("/")
    log.info("Generated download link for statement %s", stmt.id)

    return {
        "download_url": f"{base}/download/{token}",
        "expires_in_minutes": TOKEN_EXPIRY_MINUTES,
    }


@router.get("/download/{token}")
def download_file(token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=410, detail="Download link has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid download token")

    stmt = (
        db.query(Statement)
        .filter(Statement.id == payload["sid"], Statement.customer_id == payload["sub"])
        .first()
    )
    if not stmt:
        raise HTTPException(status_code=404, detail="Statement not found")

    file_path = (STORAGE_PATH / stmt.customer_id / stmt.stored_filename).resolve()

    # make sure the resolved path is still inside our storage directory this catches directory traversal if someone tampered with the db
    if not str(file_path).startswith(str(STORAGE_PATH.resolve())):
        log.warning("Blocked directory traversal attempt: %s", file_path)
        raise HTTPException(status_code=403, detail="Access denied")

    if not file_path.is_file():
        log.error("Statement file missing from disk: %s", file_path)
        raise HTTPException(status_code=404, detail="File not found on disk")

    return FileResponse(
        path=file_path,
        filename=stmt.original_filename,
        media_type="application/pdf",
    )
