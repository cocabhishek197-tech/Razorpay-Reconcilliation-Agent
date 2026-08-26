import csv

def run_deterministic_matcher():
    # 1. Load the data into lists (arrays)
    with open('razorpay_settlements.csv', 'r') as f:
        rzp_records = list(csv.DictReader(f))
        
    with open('bank_statement.csv', 'r') as f:
        bank_records = list(csv.DictReader(f))

    matched_pairs = []
    unmatched_rzp = []
    
    # We will remove items from here as they are matched
    unmatched_bank = list(bank_records) 

    # 2. Run the exact matching logic
    for rzp in rzp_records:
        match_found = False
        
        for bank in unmatched_bank:
            # Check 1: Do the amounts match exactly?
            amount_match = float(rzp['amount']) == float(bank['deposit_amount'])
            
            # Check 2: Is the exact Razorpay ID somewhere in the bank description?
            id_match = rzp['rzp_id'] in bank['description']
            
            if amount_match and id_match:
                matched_pairs.append({'rzp_id': rzp['rzp_id'], 'bank_ref_id': bank['bank_ref_id']})
                unmatched_bank.remove(bank)
                match_found = True
                break # Move to the next Razorpay record
                
        if not match_found:
            unmatched_rzp.append(rzp)

    # 3. Output the results
    print("--- DETERMINISTIC MATCHING RESULTS ---")
    print(f"Total Razorpay Records: {len(rzp_records)}")
    print(f"Exact Matches Found: {len(matched_pairs)}")
    print(f"Exceptions to send to AI (Unmatched Razorpay): {len(unmatched_rzp)}")
    print(f"Exceptions to send to AI (Unmatched Bank): {len(unmatched_bank)}")

    # 4. Save the exceptions for the AI agent
    with open('exceptions_rzp.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['rzp_id', 'amount', 'date', 'status'])
        writer.writeheader()
        writer.writerows(unmatched_rzp)
        
    with open('exceptions_bank.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['bank_ref_id', 'deposit_amount', 'transaction_date', 'description'])
        writer.writeheader()
        writer.writerows(unmatched_bank)

if __name__ == "__main__":
    run_deterministic_matcher()