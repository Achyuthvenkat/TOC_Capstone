import re

def preprocess_contract(text):
    """
    Preprocesses the contract text by:
    1. Normalizing unnecessary whitespace.
    2. Splitting the contract into individual clauses/sentences.
    3. Tokenizing each clause into words/numbers while stripping punctuation.
    4. Preserving the original text for error display.
    
    Returns a list of dictionaries, where each dictionary represents a clause:
    {
        "original_text": str,
        "tokens": list of str,
        "normalized_tokens": list of str (lowercase, for case-insensitive processing)
    }
    """
    if not text or not text.strip():
        return []
    
    # Normalize whitespace: convert multiple spaces/tabs to a single space
    normalized_text = re.sub(r'[ \t]+', ' ', text)
    
    # Split into clauses using semicolons, periods followed by whitespace, or newlines
    # Using lookbehinds to split at clause endings while keeping decimals safe
    raw_clauses = re.split(r'(?<=[.;])\s+|\n+', normalized_text)
    
    clauses = []
    for raw in raw_clauses:
        cleaned = raw.strip()
        if not cleaned:
            continue
        
        # Strip trailing clause punctuation (periods, semicolons, commas)
        # to ensure it doesn't interfere with word token matching
        clause_text_for_tokens = re.sub(r'[.;,]+$', '', cleaned).strip()
        
        # Extract word-like tokens, numeric strings, and hyphenated words
        # e.g., "Buyer's", "30", "well-known"
        raw_tokens = re.findall(r'\b\w+(?:\'\w+)?\b', clause_text_for_tokens)
        
        tokens = [t for t in raw_tokens if t]
        
        if tokens:
            clauses.append({
                "original_text": cleaned,
                "tokens": tokens,
                "normalized_tokens": [t.lower() for t in tokens]
            })
            
    return clauses
