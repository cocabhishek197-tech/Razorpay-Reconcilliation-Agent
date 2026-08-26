import os
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from app.core import parse_csv_bytes, run_pipeline

ROOT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Reconciliation")


def _api_key() -> str | None:
    return os.environ.get("GEMINI_API_KEY") or None


@app.post("/api/reconcile")
async def reconcile(rzp_file: UploadFile = File(...), bank_file: UploadFile = File(...)):
    try:
        rzp_records = parse_csv_bytes(await rzp_file.read())
        bank_records = parse_csv_bytes(await bank_file.read())
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read one of the CSV files.")

    if not rzp_records or not bank_records:
        raise HTTPException(status_code=400, detail="One of the uploaded files has no rows.")

    return run_pipeline(rzp_records, bank_records, _api_key())


@app.post("/api/sample")
async def sample():
    rzp_path = ROOT_DIR / "razorpay_settlements.csv"
    bank_path = ROOT_DIR / "bank_statement.csv"

    if not rzp_path.exists() or not bank_path.exists():
        raise HTTPException(status_code=404, detail="Sample data not found on the server.")

    rzp_records = parse_csv_bytes(rzp_path.read_bytes())
    bank_records = parse_csv_bytes(bank_path.read_bytes())

    return run_pipeline(rzp_records, bank_records, _api_key())


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
