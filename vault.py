import hashlib
import json

# =====================================================================
# PHASE 1: THE SECURITY VAULT FUNCTIONS
# =====================================================================

def mask_sensitive_string(data_string, visible_characters=4):
    """
    Takes a string like an account number or SSN and masks everything 
    except the last few characters so developers can debug safely without seeing PII.
    """
    clean_string = data_string.replace("-", "").replace(" ", "")
    
    if len(clean_string) <= visible_characters:
        return "****" 
        
    masked_part = "*" * (len(clean_string) - visible_characters)
    visible_part = clean_string[-visible_characters:]
    
    formatted_mask = "-".join([masked_part[i:i+4] for i in range(0, len(masked_part), 4)])
    return f"{formatted_mask}-{visible_part}"


def generate_crypto_token(sensitive_data):
    """
    Applies a SHA-256 cryptographic hash to a string. 
    It turns sensitive data into a completely unique, fixed-length 
    64-character signature that cannot be reversed.
    """
    data_bytes = sensitive_data.strip().encode('utf-8')
    sha256_hash = hashlib.sha256(data_bytes)
    return sha256_hash.hexdigest()

# =====================================================================
# PHASE 2: THE TOKENIZATION ENGINE
# =====================================================================

def process_client_ingestion(client_profile):
    print(f"\n⚡ INGESTING INCOMING RECORD FOR: {client_profile['client_name']} ⚡")
    
    raw_account = client_profile['bank_account_num']
    raw_ssn = client_profile['ssn']
    
    # 1. Generate Secure Masked Strings for standard application logging
    masked_account = mask_sensitive_string(raw_account)
    masked_ssn = mask_sensitive_string(raw_ssn)
    
    print("📢 [SAFE LOG]: Verifying corporate profile format...")
    print(f"   - Masked Account Pointer: {masked_account}")
    print(f"   - Masked Tax ID Pointer:  {masked_ssn}")
    
    # 2. Generate Non-Reversible Tokens for database keys
    tokenized_account_key = generate_crypto_token(raw_account)
    tokenized_ssn_key = generate_crypto_token(raw_ssn)
    
    # 3. Build the secure database record package
    secure_database_record = {
        "client_id": client_profile['client_id'],
        "client_name": client_profile['client_name'],
        "institution_domain": client_profile['institution_domain'],
        "secure_account_token": tokenized_account_key,
        "secure_ssn_token": tokenized_ssn_key
    }
    
    return secure_database_record

# =====================================================================
# PHASE 3: THE SIMULATION WORKSPACE
# =====================================================================

# Simulated incoming raw data stream from premium institutional clients
raw_client_stream = [
    {
        "client_id": 9001,
        "client_name": "Vanguard Institutional Fund",
        "institution_domain": "vanguard.com",
        "bank_account_num": "4567-8901-2345-6789",
        "ssn": "999-12-3456"
    },
    {
        "client_id": 9002,
        "client_name": "Fidelity Growth Custody",
        "institution_domain": "fidelity.com",
        "bank_account_num": "1122-3344-5566-7788",
        "ssn": "999-55-1122"
    }
]

# Run the ingestion simulation pipeline
secure_vault_storage = []

for raw_profile in raw_client_stream:
    secure_record = process_client_ingestion(raw_profile)
    secure_vault_storage.append(secure_record)

# Print the final secure database state
print("\n=============================================================")
print("          SECURE VAULT DATABASE STORAGE CONTENT             ")
print("=============================================================")
print(json.dumps(secure_vault_storage, indent=2))
# =====================================================================
# PHASE 4: THE ZERO-KNOWLEDGE LOOKUP SYSTEM
# =====================================================================

def secure_client_lookup(raw_search_query, database):
    print(f"\n🔍 [SYSTEM LOOKUP]: Searching for account ending in '{raw_search_query[-4:]}'...")
    
    # 1. We MUST hash the incoming search query before we can compare it
    search_token = generate_crypto_token(raw_search_query)
    print(f"   🔐 Generated Search Hash: {search_token[:15]}...") 
    
    # 2. Scan the secure vault for a matching hash
    for record in database:
        if record['secure_account_token'] == search_token:
            print("   ✅ MATCH FOUND IN VAULT!")
            print(f"   -> Client: {record['client_name']} (ID: {record['client_id']})")
            return
            
    print("   ❌ NO MATCH FOUND. Access Denied.")

# --- Testing the Lookup ---

# Test 1: Searching for Vanguard's exact account number
secure_client_lookup("4567-8901-2345-6789", secure_vault_storage)

# Test 2: Searching for an account number that is off by ONE single digit
secure_client_lookup("4567-8901-2345-6788", secure_vault_storage)
