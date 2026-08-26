import json

# 1. Paste the raw JSON output from your terminal right here
# (I copied a few lines from your screenshot as an example, replace it with your full output)
ai_output = """
[
  ["pay_29198827", "BNK743980", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (2516.44) reflects a 1.5% fee deduction from Razorpay amount (2554.76) with a 3-day settlement lag."],
  ["pay_97826827", "BNK751607", "Fee Deduction", "Bank deposit (3039.86) reflects a 1.5% fee deduction from Razorpay amount (3086.15) with a 3-day settlement lag."],
  ["pay_65125960", "BNK219439", "Timing Lag", "Exact amount match (2749.88) with a 1-day settlement lag."],
  ["pay_11235014", "BNK691889", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (3598.72) reflects a 1.5% fee deduction from Razorpay amount (3653.52) with a 1-day settlement lag."],
  ["pay_99272574", "BNK105313", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (2781.71) reflects a 1.5% fee deduction from Razorpay amount (2824.07) with a 2-day settlement lag."],
  ["pay_85385816", "BNK838392", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (2713.22) with a 3-day settlement lag."],
  ["pay_30558491", "N/A", "Genuinely Missing", "No corresponding bank deposit record found for amount 2666.79."],
  ["pay_72680974", "N/A", "Genuinely Missing", "No corresponding bank deposit record found for amount 4360.12."],
  ["pay_76363279", "BNK289906", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (3887.94) reflects a 1.5% fee deduction from Razorpay amount (3947.15) with a 3-day settlement lag."],
  ["pay_34187387", "BNK519055", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (2394.98) reflects a 1.5% fee deduction from Razorpay amount (2431.45) with a 1-day settlement lag."],
  ["pay_65721428", "N/A", "Genuinely Missing", "No corresponding bank deposit record found for amount 551.17."],
  ["pay_40823314", "BNK848605", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (4767.57) with a 1-day settlement lag."],
  ["pay_42701542", "BNK801544", "Fee Deduction", "Bank deposit (693.16) reflects a 1.5% fee deduction from Razorpay amount (703.72) with a 3-day settlement lag."],
  ["pay_27398026", "BNK781620", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (525.45) with a 1-day settlement lag."],
  ["pay_50323794", "BNK581533", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (940.97) with a 2-day settlement lag."],
  ["pay_33254052", "BNK793494", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (901.42) with a 3-day settlement lag."],
  ["pay_44741326", "BNK214246", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (4238.39) reflects a 1.5% fee deduction from Razorpay amount (4302.93) with a 3-day settlement lag."],
  ["pay_76680164", "BNK863521", "Fee Deduction", "Bank deposit (979.59) reflects a 1.5% fee deduction from Razorpay amount (994.51) with a 2-day settlement lag."],
  ["pay_53050889", "BNK215665", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (784.24) reflects a 1.5% fee deduction from Razorpay amount (796.18) with a 2-day settlement lag."],
  ["pay_50725088", "N/A", "Genuinely Missing", "No corresponding bank deposit record found for amount 4129.62."],
  ["pay_79619142", "BNK254492", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (4296.56) reflects a 1.5% fee deduction from Razorpay amount (4361.99) with a 2-day settlement lag."],
  ["pay_50562646", "BNK267940", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (3852.01) reflects a 1.5% fee deduction from Razorpay amount (3910.67) with a 3-day settlement lag."],
  ["pay_51005760", "BNK685743", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (3413.93) reflects a 1.5% fee deduction from Razorpay amount (3465.92) with a 2-day settlement lag."],
  ["pay_38773025", "BNK720654", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (2403.09) reflects a 1.5% fee deduction from Razorpay amount (2439.69) with a 2-day settlement lag."],
  ["pay_51683150", "BNK946070", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (4862.61) reflects a 1.5% fee deduction from Razorpay amount (4936.66) with a 1-day settlement lag."],
  ["pay_21008459", "BNK591093", "Timing Lag", "Exact amount match (607.05) with a 1-day settlement lag."],
  ["pay_49250055", "BNK602722", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (2790.15) with a 1-day settlement lag."],
  ["pay_43000710", "BNK949169", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (2541.64) with a 2-day settlement lag."],
  ["pay_50859007", "BNK843807", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (1353.04) reflects a 1.5% fee deduction from Razorpay amount (1373.64) with a 1-day settlement lag."],
  ["pay_24497691", "BNK249655", "Fee Deduction", "Matched via truncated RZP ID in description. Bank deposit (1751.61) reflects a 1.5% fee deduction from Razorpay amount (1778.28) with a 1-day settlement lag."],
  ["pay_79073401", "BNK602630", "Timing Lag", "Matched via truncated RZP ID in description. Exact amount match (3196.43) with a 2-day settlement lag."],
  ["pay_11157162", "BNK555761", "Fee Deduction", "Matched via full RZP ID in bank description. Bank deposit (4522.94) reflects a 1.5% fee deduction from Razorpay amount (4591.82) with a 3-day settlement lag."]
]
"""

def print_audit_report():
    # Load the JSON string into a standard array (list of lists)
    records = json.loads(ai_output)

    print("\n" + "="*110)
    print(" RAZORPAY AI FINANCE CONTROLLER - EXCEPTION AUDIT REPORT ".center(110, "="))
    print("="*110 + "\n")
    
    # Calculate stats using simple array logic
    total = len(records)
    missing = sum(1 for row in records if row[2] == "Genuinely Missing")
    resolved = total - missing
    
    print(f"Total Exceptions Processed by AI : {total}")
    print(f"Successfully Resolved by AI      : {resolved}")
    print(f"Flagged as Genuinely Missing     : {missing}\n")
    
    print("-" * 115)
    print(f"{'RZP ID':<15} | {'BANK ID':<12} | {'CATEGORY':<20} | {'AI REASONING'}")
    print("-" * 115)
    
    # Iterate through the array and print the table
    for row in records:
        rzp_id = row[0]
        bank_id = row[1]
        category = row[2]
        reason = row[3]
        
        # Truncate reason if it's too long for the terminal screen
        if len(reason) > 60:
            reason = reason[:57] + "..."
            
        print(f"{rzp_id:<15} | {bank_id:<12} | {category:<20} | {reason}")
        
    print("-" * 115)
    print("\n[SYSTEM] Reconciliation complete. Audit loop closed.")

if __name__ == "__main__":
    print_audit_report()