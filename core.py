import csv
import io
import json
import os

from google import genai

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")


def parse_csv_bytes(data: bytes) -> list[dict]:
    text = data.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def deterministic_match(rzp_records: list[dict], bank_records: list[dict]):
    matched = []
    unmatched_bank = list(bank_records)
    unmatched_rzp = []

    for rzp in rzp_records:
        found = None
        for bank in unmatched_bank:
            amount_match = float(rzp["amount"]) == float(bank["deposit_amount"])
            id_match = rzp["rzp_id"] in bank["description"]
            if amount_match and id_match:
                found = bank
                break

        if found:
            matched.append(
                {
                    "rzp_id": rzp["rzp_id"],
                    "bank_ref_id": found["bank_ref_id"],
                    "amount": rzp["amount"],
                    "date": rzp["date"],
                    "deposit_amount": found["deposit_amount"],
                    "transaction_date": found["transaction_date"],
                }
            )
            unmatched_bank.remove(found)
        else:
            unmatched_rzp.append(rzp)

    return matched, unmatched_rzp, unmatched_bank


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        if text.endswith("```"):
            text = text.rsplit("```", 1)[0]
        if text.lower().startswith("json"):
            text = text[4:]
    return text.strip()


def ai_reconcile(unmatched_rzp: list[dict], unmatched_bank: list[dict], api_key: str, model: str = DEFAULT_MODEL):
    if not unmatched_rzp and not unmatched_bank:
        return []

    client = genai.Client(api_key=api_key)

    rzp_arr = [[r["rzp_id"], r["amount"], r["date"], r["status"]] for r in unmatched_rzp]
    bank_arr = [
        [b["bank_ref_id"], b["deposit_amount"], b["transaction_date"], b["description"]]
        for b in unmatched_bank
    ]

    prompt = f"""
    You are an expert Finance Controller AI.
    I am providing you with two arrays of unmatched transaction data.

    Array 1 (Razorpay Exceptions): [rzp_id, amount, date, status]
    {rzp_arr}

    Array 2 (Bank Exceptions): [bank_ref_id, deposit_amount, transaction_date, description]
    {bank_arr}

    Your task is to reconcile these arrays and find the hidden pairs.

    Reconciliation Rules:
    1. Processing Fees: A bank deposit might be exactly 1.5% less than the Razorpay amount.
    2. Date Lags: The bank transaction date might lag the Razorpay date by 1 to 3 days.
    3. Garbled Text: The bank description might be messy, but could contain fragments of the rzp_id.

    Every rzp_id from Array 1 must appear exactly once in the output, either matched to a
    bank_ref_id or marked "N/A" with category "Genuinely Missing".

    Output Format:
    Return ONLY a raw JSON array of arrays containing the matched results and exceptions. Do not use markdown blocks.
    Format exactly like this:
    [
      ["rzp_id", "bank_ref_id", "Category (Fee Deduction / Timing Lag / Genuinely Missing)", "Plain English Reasoning"]
    ]
    """

    response = client.models.generate_content(model=model, contents=prompt)
    rows = json.loads(_strip_code_fence(response.text))

    return [
        {
            "rzp_id": row[0],
            "bank_ref_id": row[1],
            "category": row[2],
            "reasoning": row[3],
        }
        for row in rows
    ]


def run_pipeline(rzp_records: list[dict], bank_records: list[dict], api_key: str | None, model: str = DEFAULT_MODEL):
    matched, unmatched_rzp, unmatched_bank = deterministic_match(rzp_records, bank_records)

    ai_results = []
    ai_error = None

    if unmatched_rzp or unmatched_bank:
        if api_key:
            try:
                ai_results = ai_reconcile(unmatched_rzp, unmatched_bank, api_key, model)
            except Exception as exc:  # malformed AI response, network error, etc.
                ai_error = str(exc)
        else:
            ai_error = "GEMINI_API_KEY not configured on the server."

    resolved = [r for r in ai_results if r["bank_ref_id"] not in (None, "", "N/A")]
    missing = [r for r in ai_results if r["bank_ref_id"] in (None, "", "N/A")]

    covered_ids = {r["rzp_id"] for r in ai_results}
    for r in unmatched_rzp:
        if r["rzp_id"] not in covered_ids:
            missing.append(
                {
                    "rzp_id": r["rzp_id"],
                    "bank_ref_id": "N/A",
                    "category": "Unresolved",
                    "reasoning": ai_error or "Not processed.",
                }
            )

    summary = {
        "total": len(rzp_records),
        "matched": len(matched),
        "resolved": len(resolved),
        "missing": len(missing),
    }

    return {
        "summary": summary,
        "matched": matched,
        "resolved": resolved,
        "missing": missing,
        "unmatched_bank": unmatched_bank,
        "ai_error": ai_error,
    }
