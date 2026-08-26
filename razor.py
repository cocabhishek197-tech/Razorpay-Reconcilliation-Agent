import csv
import random
from datetime import datetime, timedelta

def generate_datasets(num_records=50):
    rzp_filename = 'razorpay_settlements.csv'
    bank_filename = 'bank_statement.csv'
    
    # 1. Setup Data Structures
    rzp_data = []
    bank_data = []
    
    base_date = datetime(2026, 8, 1)
    
    for i in range(num_records):
        # --- GENERATE GROUND TRUTH (RAZORPAY) ---
        rzp_id = f"pay_{random.randint(10000000, 99999999)}"
        amount = round(random.uniform(500.0, 5000.0), 2)
        tx_date = base_date + timedelta(days=random.randint(0, 10))
        
        rzp_record = {
            'rzp_id': rzp_id,
            'amount': amount,
            'date': tx_date.strftime('%Y-%m-%d'),
            'status': 'settled'
        }
        rzp_data.append(rzp_record)
        
        # --- GENERATE CHAOS (BANK STATEMENT) ---
        
        # Chaos Rule 1: Missing Records (5% chance the bank just doesn't have it yet)
        if random.random() < 0.05:
            continue
            
        # Chaos Rule 2: Date Lags (Settlement takes 1 to 3 days)
        lag_days = random.randint(1, 3)
        bank_date = tx_date + timedelta(days=lag_days)
        
        # Chaos Rule 3: Fee Deductions (30% chance a 1.5% fee is deducted)
        bank_amount = amount
        if random.random() < 0.30:
            bank_amount = round(amount * 0.985, 2)
            
        # Chaos Rule 4: Garbled Narration (Sometimes clean, sometimes truncated)
        narration_rand = random.random()
        if narration_rand < 0.60:
            narration = f"NEFT-RZP-{rzp_id}-SETTLEMENT" # Easy match
        elif narration_rand < 0.90:
            narration = f"RZP SETTLE {rzp_id[:9]}" # Partial ID match
        else:
            narration = f"INWARD REMITTANCE {random.randint(1000,9999)}" # No ID match at all
            
        bank_record = {
            'bank_ref_id': f"BNK{random.randint(100000, 999999)}",
            'deposit_amount': bank_amount,
            'transaction_date': bank_date.strftime('%Y-%m-%d'),
            'description': narration
        }
        bank_data.append(bank_record)

    # 2. Shuffle bank data so it's not strictly ordered
    random.shuffle(bank_data)

    # 3. Write to CSVs
    with open(rzp_filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['rzp_id', 'amount', 'date', 'status'])
        writer.writeheader()
        writer.writerows(rzp_data)

    with open(bank_filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['bank_ref_id', 'deposit_amount', 'transaction_date', 'description'])
        writer.writeheader()
        writer.writerows(bank_data)

    print(f"Generated {len(rzp_data)} Razorpay records.")
    print(f"Generated {len(bank_data)} Bank records (with intentional chaos).")

if __name__ == "__main__":
    generate_datasets(50)