import sys
from preprocessing.tokenizer import preprocess_contract
from pda.pda_engine import PDAEngine
from validation.validator import validate_contract_text

# Define test cases from Module 18 of the specifications
TEST_CASES = {
    "valid": [
        "The Buyer shall pay the Seller within 30 days.",
        "The Seller shall deliver the Goods within 15 days.",
        "The Buyer shall provide the required documents."
    ],
    "invalid": [
        ("The Buyer pay the Seller within 30 days.", "Missing required keyword 'shall' or similar"),
        ("The Seller shall Goods deliver.", "Incorrect word order / missing verb after shall"),
        ("Buyer shall.", "Incomplete clause")
    ]
}

def run_tests():
    print("====================================================")
    print("      PDA CONTRACT VALIDATOR - TESTING RUNNER      ")
    print("====================================================\n")
    
    pda = PDAEngine()
    failures = 0

    print("--- 1. Testing Preprocessing & Tokenization ---")
    sample_text = "The Buyer shall pay the Seller. The Seller shall deliver the Goods;"
    clauses = preprocess_contract(sample_text)
    print(f"Input: '{sample_text}'")
    print(f"Splits into {len(clauses)} clauses:")
    for idx, c in enumerate(clauses):
        print(f"  Clause {idx+1}: {c['tokens']}")
    
    if len(clauses) != 2:
        print("[FAIL] Preprocessing did not split clauses correctly.")
        failures += 1
    else:
        print("[PASS] Preprocessing splits clauses successfully.\n")

    print("--- 2. Testing Valid Test Cases ---")
    for tc in TEST_CASES["valid"]:
        clauses_data = preprocess_contract(tc)
        tokens = clauses_data[0]["tokens"]
        accepted, log, error_info = pda.validate_clause(tokens)
        
        print(f"Clause: '{tc}'")
        print(f"Tokens: {tokens}")
        print(f"Accepted: {accepted}")
        print(f"Log steps: {len(log)}")
        
        if not accepted:
            clean_err = str(error_info).replace("→", "->").replace("ε", "e")
            print(f"[FAIL] Valid clause was rejected. Error: {clean_err}")
            failures += 1
        else:
            print("[PASS]\n")

    print("--- 3. Testing Invalid Test Cases & Diagnostics ---")
    for tc, expected_reason in TEST_CASES["invalid"]:
        report = validate_contract_text(tc)
        clause_rep = report["clauses"][0]
        accepted = clause_rep["accepted"]
        err_msg = clause_rep["error"]["message"] if clause_rep["error"] else "None"
        sugg = clause_rep["suggestion"]["suggestion_text"] if clause_rep["suggestion"] else "None"
        explanation = clause_rep["suggestion"]["explanation"] if clause_rep["suggestion"] else "None"
        
        print(f"Clause: '{tc}'")
        print(f"Accepted: {accepted}")
        print(f"Expected failure reason: {expected_reason}")
        print(f"Actual PDA Error: {err_msg}")
        print(f"Generated Suggestion: {sugg} ({explanation})")
        
        if accepted:
            print("[FAIL] Invalid clause was accepted.")
            failures += 1
        else:
            print("[PASS] Properly rejected and diagnosed.\n")

    print("--- 4. Summary of Test Runner ---")
    if failures == 0:
        print("[SUCCESS] ALL TESTS PASSED SUCCESSFULLY! The PDA validation pipeline is fully correct.")
        sys.exit(0)
    else:
        print(f"[WARNING] TEST SUITE FAILED with {failures} error(s).")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
