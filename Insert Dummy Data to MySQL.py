import random
from faker import Faker
from datetime import datetime
import mysql.connector

# Konfigurasi koneksi MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="performancetestBNI",  # 🔁 Ganti dengan password MySQL kamu
    database="performance_test"
)
cursor = conn.cursor()

fake = Faker()
NUM_ACCOUNTS = 1000
NUM_TRX = 1_000_000
CREATED_BY = "Performance Test"

# Fungsi nomor HP Indonesia
def generate_indonesian_phone_number():
    prefixes = ['812', '813', '815', '816', '817', '818', '819',
                '821', '822', '823',
                '852', '853', '855', '856', '857', '858',
                '877', '878', '879']
    prefix = random.choice(prefixes)
    number = ''.join([str(random.randint(0, 9)) for _ in range(7)])
    return f"+62{prefix}{number}"

# Generate & insert accounts
account_numbers = []

print("📥 Inserting accounts...")
for i in range(NUM_ACCOUNTS):
    account_id = f"ACC{i:06d}"
    account_number = f"{fake.unique.random_number(digits=12):012}"
    account_numbers.append(account_number)
    nama = fake.name()
    email = fake.email()
    no_hp = generate_indonesian_phone_number()
    saldo = round(random.uniform(1_000_000, 100_000_000), 2)
    now = datetime.now()

    cursor.execute("""
        INSERT INTO account (
            id, account_number, nama_nasabah, email, no_hp, saldo,
            created_by, created_at, updated_by, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (account_id, account_number, nama, email, no_hp, saldo,
          CREATED_BY, now, CREATED_BY, now))

    # Commit per 100 record agar lebih cepat dan aman
    if i % 100 == 0:
        conn.commit()
        print(f"Inserted {i} accounts...")

conn.commit()
print("✅ All accounts inserted.")

# Generate & insert transactions
print("📥 Inserting transfer transactions...")
for i in range(NUM_TRX):
    trx_id = f"TRX{i:07d}"
    stage_id = f"STAGE{i:07d}"
    source_account = random.choice(account_numbers)
    dest_account = random.choice(account_numbers)
    
    while dest_account == source_account:
        dest_account = random.choice(account_numbers)
    
    amount = round(random.uniform(10_000, 5_000_000), 2)
    now = datetime.now()
    status = random.choice(["SUCCESS", "PENDING", "FAILED"])

    # Insert into transfer_stage
    cursor.execute("""
        INSERT INTO transfer_stage (
            id, source_account_number, destination_account, currency, amount,
            created_by, created_at, updated_by, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (stage_id, source_account, dest_account, "IDR", amount,
          CREATED_BY, now, CREATED_BY, now))

    # Insert into transfer_trx
    cursor.execute("""
        INSERT INTO transfer_trx (
            id, source_account_number, destination_account, transfer_stage_id, status,
            created_by, created_at, updated_by, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (trx_id, source_account, dest_account, stage_id, status,
          CREATED_BY, now, CREATED_BY, now))

    # Commit per 10,000 records
    if i % 10000 == 0:
        conn.commit()
        print(f"Inserted {i} transfer transactions...")

conn.commit()
print("✅ All transfer transactions inserted.")

# Tutup koneksi
cursor.close()
conn.close()
print("✅ Done. Data inserted directly into MySQL.")
