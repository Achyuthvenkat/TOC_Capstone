from grammar.grammar_rules import NON_TERMINAL_DESCRIPTIONS, TERMINAL_EXAMPLES

def detect_clause_error(tokens, error_info):
    """
    Analyzes the failure point of the PDA validation and generates
    a user-friendly, educational error description.
    
    Args:
        tokens (list of str): The tokens in the clause.
        error_info (dict): The diagnostic error info from the PDA.
        
    Returns:
        dict: A dictionary containing:
            - "index": the index of the error token
            - "token": the token causing the error (or "EOF")
            - "message": the descriptive error message
            - "expected": what was expected on the stack at this point
    """
    if not error_info:
        return {
            "index": -1,
            "token": "",
            "message": "Unknown parsing error.",
            "expected": "Unknown"
        }
        
    idx = error_info["error_index"]
    unexpected_token = error_info["unexpected_token"]
    expected_symbols = error_info["expected_symbols"]
    stack_state = error_info["stack_state"]
    
    expected_top = expected_symbols[0] if expected_symbols else None
    
    # 1. Handle EOF (End of File / Input ran out early)
    if unexpected_token == "EOF":
        if expected_top == "OBLIGATION":
            message = "Incomplete clause. Expected an obligation modal verb (such as 'shall', 'must', 'will', 'may') at the end."
        elif expected_top in ["pay", "deliver", "maintain", "terminate", "provide"]:
            message = f"Incomplete clause. Expected the action verb '{expected_top}' at the end."
        elif expected_top in ["OBJECT", "OBJ_NOUN", "CONF_OBJECT"]:
            message = "Incomplete clause. Expected an object (such as 'the Seller', 'the Goods', 'confidentiality') at the end."
        elif expected_top in ["TIME", "TERM_TIME", "PREPOSITION", "NUMBER", "TIME_UNIT"]:
            message = "Incomplete clause. Expected a time constraint expression (such as 'within 30 days') at the end."
        elif expected_top == "SUBJECT":
            message = "Incomplete clause. Expected a subject (such as 'The Buyer' or 'The Seller') at the end."
        else:
            readable_exp = NON_TERMINAL_DESCRIPTIONS.get(expected_top, expected_top) if expected_top else "EOF"
            message = f"Incomplete clause. Expected further structure: {readable_exp}."
            
        return {
            "index": len(tokens),
            "token": "EOF",
            "message": message,
            "expected": expected_top
        }
        
    # 2. Handle unexpected token in the middle/start of clause
    # Let's check what was on top of the stack when matching failed
    if expected_top == "OBLIGATION":
        message = f"Missing required obligation verb (such as 'shall', 'must', 'will') before '{unexpected_token}'."
        
    elif expected_top in ["pay", "deliver", "maintain", "terminate", "provide"]:
        # If the expected terminal is an action verb, but we found something else
        message = f"Expected the action verb '{expected_top}' for this clause type, but found '{unexpected_token}' instead."
        
    elif expected_top in ["SUBJECT", "DET", "SUBJ_NOUN"]:
        if idx == 0:
            message = f"Invalid start of clause. Expected a grammatical subject (such as 'The Buyer' or 'The Seller'), but found '{unexpected_token}'."
        else:
            message = f"Expected a subject noun or article before '{unexpected_token}'."
            
    elif expected_top in ["OBJECT", "OBJ_NOUN", "CONF_OBJECT"]:
        message = f"Expected a contract object (such as 'the Goods', 'the Agreement', 'confidentiality') after the action verb, but found '{unexpected_token}'."
        
    elif expected_top in ["TIME", "TERM_TIME", "PREPOSITION"]:
        message = f"Expected a time preposition (such as 'within', 'in') or notice constraint, but found '{unexpected_token}'."
        
    elif expected_top == "NUMBER":
        message = f"Expected a numeric value (e.g., number of days) after preposition, but found '{unexpected_token}'."
        
    elif expected_top == "TIME_UNIT":
        message = f"Expected a time unit (such as 'days', 'weeks', 'months') after the number, but found '{unexpected_token}'."
        
    elif expected_top == "EOF":
        # The stack was empty, meaning the parser successfully completed the clause
        # but there are still tokens left.
        message = f"Extra unexpected text '{unexpected_token}' found after a structurally complete clause."
        
    else:
        # Generic catch-all
        readable_exp = NON_TERMINAL_DESCRIPTIONS.get(expected_top, expected_top) if expected_top else "EOF"
        message = f"Unexpected token '{unexpected_token}'. Expected grammatical element: {readable_exp}."
        
    return {
        "index": idx,
        "token": unexpected_token,
        "message": message,
        "expected": expected_top
    }
