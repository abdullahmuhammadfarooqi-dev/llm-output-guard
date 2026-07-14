import re
import sys
from pydantic import BaseModel, ValidationError

# Define the Pydantic model
class Transaction(BaseModel):
    transaction_id: str
    amount: float
    currency: str
    category: str

def parse_transaction(raw_text: str) -> Transaction:
    """
    Cleans up markdown fences (```json and ```) and chatty text,
    then validates the JSON string using Transaction.model_validate_json().
    """
    # LLM Retry Logic: A one-time retry would catch the ValidationError here,
    # resend the error message and raw_text back to the LLM for correction,
    # and try parsing the second attempt, failing loudly if it fails again.
    # 1. Try to extract content inside markdown fences (```json ... ``` or ``` ... ```)
    code_block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_text)
    if code_block_match:
        candidate = code_block_match.group(1).strip()
    else:
        # 2. Otherwise, look for the first '{' and last '}' to strip chatty text
        json_match = re.search(r"(\{[\s\S]*\})", raw_text)
        if json_match:
            candidate = json_match.group(1).strip()
        else:
            candidate = raw_text.strip()
            
    try:
        return Transaction.model_validate_json(candidate)
    except ValidationError as e:
        print(f"Validation failed for raw_text:\n{raw_text}")
        print(f"Error details:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    # Test case (a): Valid JSON
    case_a = '{"transaction_id": "tx_001", "amount": 120.50, "currency": "USD", "category": "shopping"}'
    
    # Test case (b): JSON missing 'currency' with 'amount' as 'lots'
    case_b = '{"transaction_id": "tx_002", "amount": "lots", "category": "groceries"}'
    
    # Test case (c): Valid JSON wrapped in markdown with a chatty sentence before it
    case_c = (
        "Here are the transaction details you requested:\n"
        "```json\n"
        '{"transaction_id": "tx_003", "amount": 15.00, "currency": "EUR", "category": "entertainment"}\n'
        "```"
    )

    print("--- Running Test Case (a): Valid JSON ---")
    result_a = parse_transaction(case_a)
    print(f"Result: {result_a}\n")

    print("--- Running Test Case (b): Invalid JSON (missing 'currency', 'amount' as 'lots') ---")
    result_b = parse_transaction(case_b)
    print(f"Result: {result_b}\n")

    print("--- Running Test Case (c): Wrapped in markdown with chatty sentence ---")
    result_c = parse_transaction(case_c)
    print(f"Result: {result_c}\n")
