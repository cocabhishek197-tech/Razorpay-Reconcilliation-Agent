import csv
import os
from google import genai

# 1. Setup API Key (Put your real key back here!)
os.environ["GEMINI_API_KEY"] = ""
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def run_ai_reasoner():
    # 2. Load data into 2D arrays
    rzp_exceptions = []
    with open('exceptions_rzp.csv', 'r') as f:
        reader = csv.reader(f)
        next(reader) 
        for row in reader:
            rzp_exceptions.append(row) 

    bank_exceptions = []
    with open('exceptions_bank.csv', 'r') as f:
        reader = csv.reader(f)
        next(reader) 
        for row in reader:
            bank_exceptions.append(row) 

    print(f"Loaded {len(rzp_exceptions)} Razorpay and {len(bank_exceptions)} Bank records into arrays.")

    # 3. Construct the strict prompt
    prompt = f"""
    You are an expert Finance Controller AI. 
    I am providing you with two arrays of unmatched transaction data.
    
    Array 1 (Razorpay Exceptions): [rzp_id, amount, date, status]
    {rzp_exceptions}
    
    Array 2 (Bank Exceptions): [bank_ref_id, deposit_amount, transaction_date, description]
    {bank_exceptions}
    
    Your task is to reconcile these arrays and find the hidden pairs.
    
    Reconciliation Rules:
    1. Processing Fees: A bank deposit might be exactly 1.5% less than the Razorpay amount.
    2. Date Lags: The bank transaction date might lag the Razorpay date by 1 to 3 days.
    3. Garbled Text: The bank description might be messy, but could contain fragments of the rzp_id.
    
    Output Format:
    Return ONLY a raw JSON array of arrays containing the matched results and exceptions. Do not use markdown blocks.
    Format exactly like this:
    [
      ["rzp_id", "bank_ref_id", "Category (Fee Deduction / Timing Lag / Genuinely Missing)", "Plain English Reasoning"]
    ]
    """

    # 4. Call the LLM using the new SDK
    print("Sending arrays to AI for reasoning... (this takes a few seconds)")
    response = client.models.generate_content(
        model='gemini-3.6-flash',  # <-- The version the API requested
        contents=prompt
    )
    
    # 5. Output the results
    print("\n--- AI RECONCILIATION RESULTS ---")
    print(response.text)

if __name__ == "__main__":
    run_ai_reasoner()