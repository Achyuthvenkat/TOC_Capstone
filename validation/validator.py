from preprocessing.tokenizer import preprocess_contract
from pda.pda_engine import PDAEngine
from validation.error_detector import detect_clause_error
from validation.suggestions import generate_clause_suggestion

def extract_matched_clause_type(log):
    """
    Scans the PDA transition log to find which CFG clause rule was selected.
    E.g. looks for "POP CLAUSE, PUSH PAYMENT_CLAUSE".
    """
    for step in log:
        action = step.get("action", "")
        if "POP CLAUSE, PUSH" in action:
            parts = action.split("PUSH ")
            if len(parts) > 1:
                return parts[1]
    return None

def validate_contract_text(text):
    """
    Validates a full contract by preprocessing it into clauses and running the PDA
    validation engine on each clause.
    
    Returns:
        dict: A comprehensive validation report dictionary.
    """
    clauses_data = preprocess_contract(text)
    
    if not clauses_data:
        return {
            "total_clauses": 0,
            "valid_count": 0,
            "invalid_count": 0,
            "score": 0,
            "pda_status": "REJECTED",
            "clauses": [],
            "message": "No clauses found to validate."
        }
        
    pda = PDAEngine()
    validated_clauses = []
    valid_count = 0
    invalid_count = 0
    
    for i, clause in enumerate(clauses_data):
        tokens = clause["tokens"]
        original = clause["original_text"]
        
        # Run PDA
        accepted, log, error_info = pda.validate_clause(tokens)
        
        clause_report = {
            "index": i + 1,
            "original_text": original,
            "tokens": tokens,
            "accepted": accepted,
            "pda_log": log
        }
        
        if accepted:
            valid_count += 1
            # Extract which grammar rule was selected
            matched_rule = extract_matched_clause_type(log)
            clause_report["grammar_status"] = "VALID"
            clause_report["matched_rule"] = matched_rule or "CLAUSE"
            clause_report["error"] = None
            clause_report["suggestion"] = None
        else:
            invalid_count += 1
            # Analyze error and generate suggestion
            err = detect_clause_error(tokens, error_info)
            sugg = generate_clause_suggestion(tokens, error_info)
            
            clause_report["grammar_status"] = "INVALID"
            clause_report["matched_rule"] = "UNKNOWN"
            clause_report["error"] = err
            clause_report["suggestion"] = sugg
            
        validated_clauses.append(clause_report)
        
    # Calculate scores
    total = len(validated_clauses)
    score = int((valid_count / total) * 100) if total > 0 else 0
    
    # Determine overall PDA acceptance status
    if valid_count == total:
        pda_status = "ACCEPTED"
    elif valid_count > 0:
        pda_status = "PARTIALLY ACCEPTED"
    else:
        pda_status = "REJECTED"
        
    return {
        "total_clauses": total,
        "valid_count": valid_count,
        "invalid_count": invalid_count,
        "score": score,
        "pda_status": pda_status,
        "clauses": validated_clauses
    }
