from pda.pda_engine import PDAEngine

def format_sentence(tokens):
    """Formats a list of tokens into a properly capitalized sentence ending with a period."""
    if not tokens:
        return ""
    
    # Capitalize the first word
    words = list(tokens)
    words[0] = words[0].capitalize()
    
    # Join and add period
    sentence = " ".join(words)
    if not sentence.endswith('.'):
        sentence += "."
    return sentence

def generate_clause_suggestion(tokens, error_info):
    """
    Generates a grammatically correct suggestion for an invalid clause.
    Tries editing the input and verifying it using the PDA engine.
    Falls back to a matching clause template if edits fail.
    
    Returns:
        dict: {
            "suggestion_text": str,
            "explanation": str
        }
    """
    if not error_info:
        return {
            "suggestion_text": "Please check the clause structure.",
            "explanation": "No diagnostic details available."
        }
        
    pda = PDAEngine()
    idx = error_info["error_index"]
    unexpected = error_info["unexpected_token"]
    expected_symbols = error_info["expected_symbols"]
    expected = expected_symbols[0] if expected_symbols else None
    
    # Determine the clause type template fallback
    clause_text_lower = " ".join(tokens).lower()
    
    # Determine the closest legal template based on matching keywords
    if "pay" in clause_text_lower or "buyer" in clause_text_lower:
        fallback_suggestion = "The Buyer shall pay the Seller within 30 days."
        fallback_explanation = "Structured as a standard Payment Clause."
    elif "deliver" in clause_text_lower or "goods" in clause_text_lower:
        fallback_suggestion = "The Seller shall deliver the Goods within 15 days."
        fallback_explanation = "Structured as a standard Delivery Clause."
    elif "confidentiality" in clause_text_lower or "maintain" in clause_text_lower:
        fallback_suggestion = "The Party shall maintain confidentiality of the information."
        fallback_explanation = "Structured as a standard Confidentiality Clause."
    elif "terminate" in clause_text_lower or "notice" in clause_text_lower or "agreement" in clause_text_lower:
        fallback_suggestion = "Either Party may terminate the Agreement with 30 days notice."
        fallback_explanation = "Structured as a standard Termination Clause."
    else:
        fallback_suggestion = "The Buyer shall provide the required documents."
        fallback_explanation = "Structured as a standard General Obligation Clause."
        
    # Helper to check if a list of tokens is valid under our PDA
    def is_valid(t_list):
        accepted, _, _ = pda.validate_clause(t_list)
        return accepted

    candidates = []

    # 1. Handle Incomplete Clause (Unexpected Token is EOF)
    if unexpected == "EOF":
        # Check what is expected next on the stack
        if expected == "OBLIGATION":
            # Insert 'shall'
            candidates.append((tokens + ["shall"], "Add the obligation verb 'shall'"))
        elif expected in ["pay", "deliver", "maintain", "terminate", "provide"]:
            # Insert expected verb and a default object/time
            v = expected
            if v == "pay":
                candidates.append((tokens + ["pay", "the", "Seller", "within", "30", "days"], "Add 'pay the Seller within 30 days'"))
            elif v == "deliver":
                candidates.append((tokens + ["deliver", "the", "Goods", "within", "15", "days"], "Add 'deliver the Goods within 15 days'"))
            elif v == "maintain":
                candidates.append((tokens + ["maintain", "confidentiality"], "Add 'maintain confidentiality'"))
            elif v == "terminate":
                candidates.append((tokens + ["terminate", "the", "Agreement", "with", "30", "days", "notice"], "Add 'terminate the Agreement with 30 days notice'"))
            elif v == "provide":
                candidates.append((tokens + ["provide", "the", "required", "documents"], "Add 'provide the required documents'"))
        elif expected in ["OBJECT", "OBJ_NOUN", "CONF_OBJECT"]:
            # Insert appropriate object
            if "pay" in clause_text_lower:
                candidates.append((tokens + ["the", "Seller"], "Add direct object 'the Seller'"))
            elif "deliver" in clause_text_lower:
                candidates.append((tokens + ["the", "Goods"], "Add direct object 'the Goods'"))
            elif "maintain" in clause_text_lower:
                candidates.append((tokens + ["confidentiality"], "Add object 'confidentiality'"))
            elif "terminate" in clause_text_lower:
                candidates.append((tokens + ["the", "Agreement"], "Add object 'the Agreement'"))
            else:
                candidates.append((tokens + ["documents"], "Add object 'documents'"))
        elif expected in ["TIME", "TERM_TIME", "PREPOSITION"]:
            if "terminate" in clause_text_lower:
                candidates.append((tokens + ["with", "30", "days", "notice"], "Add notice time limit 'with 30 days notice'"))
            else:
                candidates.append((tokens + ["within", "30", "days"], "Add time limit 'within 30 days'"))
        elif expected == "TIME_UNIT":
            candidates.append((tokens + ["days"], "Add time unit 'days'"))
            
    # 2. Handle Misplaced or Extra Words (Unexpected token is NOT EOF)
    else:
        # A. Try deletion (remove the unexpected token)
        del_tokens = tokens[:idx] + tokens[idx+1:]
        candidates.append((del_tokens, f"Remove the unexpected word '{unexpected}'"))
        
        # Determine likely insertions based on expected symbol
        insert_words = []
        if expected == "OBLIGATION":
            insert_words = ["shall", "must", "may"]
        elif expected in ["pay", "deliver", "maintain", "terminate", "provide"]:
            insert_words = [expected]
        elif expected == "DET":
            insert_words = ["the", "either"]
        elif expected == "PREPOSITION":
            insert_words = ["within", "with"]
        elif expected == "NUMBER":
            insert_words = ["30", "15"]
        elif expected == "TIME_UNIT":
            insert_words = ["days"]
            
        # B. Try inserting expected symbol before the unexpected one
        for w in insert_words:
            ins_tokens = tokens[:idx] + [w] + tokens[idx:]
            candidates.append((ins_tokens, f"Insert '{w}' before '{unexpected}'"))
            
        # C. Try replacing the unexpected symbol with expected one
        for w in insert_words:
            rep_tokens = tokens[:idx] + [w] + tokens[idx+1:]
            candidates.append((rep_tokens, f"Replace '{unexpected}' with '{w}'"))
            
        # D. Try swapping unexpected and next (common word order error)
        if idx + 1 < len(tokens):
            swap_tokens = list(tokens)
            swap_tokens[idx], swap_tokens[idx+1] = swap_tokens[idx+1], swap_tokens[idx]
            candidates.append((swap_tokens, f"Swap word order of '{unexpected}' and '{tokens[idx+1]}'"))

    # Test all candidates through the PDA to see if any become valid
    for cand_tokens, explanation in candidates:
        if is_valid(cand_tokens):
            return {
                "suggestion_text": format_sentence(cand_tokens),
                "explanation": explanation
            }
            
    # If no automated candidate fits, return the template fallback
    return {
        "suggestion_text": fallback_suggestion,
        "explanation": f"Structure mismatch. Suggested correction: {fallback_explanation}"
    }
