from pda.pda_engine import PDAEngine
from preprocessing.tokenizer import preprocess_contract

def get_simulation_steps(clause_text):
    """
    Preprocesses and simulates a single clause string.
    Returns the tokens and the step-by-step transition logs for frontend playback.
    """
    clauses = preprocess_contract(clause_text)
    if not clauses:
        return {
            "tokens": [],
            "accepted": False,
            "steps": [],
            "error": "Empty or invalid input clause."
        }
        
    clause_data = clauses[0]
    tokens = clause_data["tokens"]
    
    pda = PDAEngine()
    accepted, steps, error_info = pda.validate_clause(tokens)
    
    # Format error info for serializability
    serializable_error = None
    if error_info:
        serializable_error = {
            "error_index": error_info["error_index"],
            "unexpected_token": error_info["unexpected_token"],
            "expected_symbols": error_info["expected_symbols"],
            "stack_state": list(error_info["stack_state"])
        }
        
    return {
        "tokens": tokens,
        "accepted": accepted,
        "steps": steps,
        "error_info": serializable_error
    }
