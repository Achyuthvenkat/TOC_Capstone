# Context-Free Grammar (CFG) Rules for Legal Contract Clause Validation
#
# Non-terminals are UPPERCASE.
# Terminals are lowercase strings.
# The special symbol "NUMBER" matches any numeric token dynamically.

START_SYMBOL = "S"

CFG_RULES = {
    "S": [
        ["CLAUSE"]
    ],
    "CLAUSE": [
        ["PAYMENT_CLAUSE"],
        ["DELIVERY_CLAUSE"],
        ["CONFIDENTIALITY_CLAUSE"],
        ["TERMINATION_CLAUSE"],
        ["OBLIGATION_CLAUSE"]
    ],
    
    # Clause Types
    "PAYMENT_CLAUSE": [
        ["SUBJECT", "OBLIGATION", "pay", "OBJECT", "TIME"],
        ["SUBJECT", "OBLIGATION", "pay", "OBJECT"]
    ],
    "DELIVERY_CLAUSE": [
        ["SUBJECT", "OBLIGATION", "deliver", "OBJECT", "TIME"],
        ["SUBJECT", "OBLIGATION", "deliver", "OBJECT"]
    ],
    "CONFIDENTIALITY_CLAUSE": [
        ["SUBJECT", "OBLIGATION", "maintain", "CONF_OBJECT"]
    ],
    "TERMINATION_CLAUSE": [
        ["SUBJECT", "OBLIGATION", "terminate", "OBJECT", "TERM_TIME"],
        ["SUBJECT", "OBLIGATION", "terminate", "OBJECT"]
    ],
    "OBLIGATION_CLAUSE": [
        ["SUBJECT", "OBLIGATION", "provide", "OBJECT"]
    ],
    
    # Subject Component
    "SUBJECT": [
        ["DET", "SUBJ_NOUN"],
        ["SUBJ_NOUN"]
    ],
    "DET": [
        ["the"], ["a"], ["either"], ["each"], ["both"]
    ],
    "SUBJ_NOUN": [
        ["buyer"], ["buyer's"], ["seller"], ["seller's"], ["party"], ["parties"], ["client"], ["provider"], ["contractor"]
    ],
    
    # Obligation / Modal Component
    "OBLIGATION": [
        ["shall"], ["must"], ["will"], ["may"]
    ],
    
    # Object Component
    "OBJECT": [
        ["DET", "OBJ_NOUN"],
        ["OBJ_NOUN"]
    ],
    "OBJ_NOUN": [
        ["buyer"], ["seller"], ["party"], ["parties"], ["client"], ["provider"], ["goods"], ["product"], ["agreement"], ["contract"], ["documents"], ["services"], ["information"], ["required", "documents"]
    ],
    
    # Confidentiality Specific Object
    "CONF_OBJECT": [
        ["confidentiality"],
        ["confidentiality", "of", "DET", "information"],
        ["confidentiality", "of", "information"]
    ],
    
    # Time Component
    "TIME": [
        ["PREPOSITION", "NUMBER", "TIME_UNIT"]
    ],
    "TERM_TIME": [
        ["PREPOSITION", "NUMBER", "TIME_UNIT", "notice"],
        ["PREPOSITION", "NUMBER", "TIME_UNIT"]
    ],
    "PREPOSITION": [
        ["within"], ["with"], ["in"]
    ],
    "TIME_UNIT": [
        ["days"], ["months"], ["weeks"]
    ],
    "NUMBER": [
        ["NUMBER"]  # Placeholder for a dynamic numeric match (e.g. 15, 30, etc.)
    ]
}

# Descriptions of all Non-Terminals for the GUI
NON_TERMINAL_DESCRIPTIONS = {
    "S": "Start Symbol (Root of the parsing tree)",
    "CLAUSE": "Legal Clause category (Payment, Delivery, Confidentiality, Termination, or General Obligation)",
    "PAYMENT_CLAUSE": "Structure of a payment agreement clause",
    "DELIVERY_CLAUSE": "Structure of a delivery requirement clause",
    "CONFIDENTIALITY_CLAUSE": "Structure of a confidentiality maintenance clause",
    "TERMINATION_CLAUSE": "Structure of a termination notice clause",
    "OBLIGATION_CLAUSE": "Structure of a general obligation/provision clause",
    "SUBJECT": "Grammatical subject (e.g. 'The Buyer', 'Seller', 'Either Party')",
    "DET": "Determiners/Articles ('the', 'a', 'either', 'each', 'both')",
    "SUBJ_NOUN": "Subject Nouns referring to legal entities",
    "OBLIGATION": "Modal auxiliary verbs indicating duty or permission ('shall', 'must', 'will', 'may')",
    "OBJECT": "Direct grammatical object (e.g. 'the Seller', 'goods', 'agreement')",
    "OBJ_NOUN": "Object Nouns referring to entities, items, or agreements",
    "CONF_OBJECT": "Specific object structure for confidentiality clauses",
    "TIME": "Time constraints (e.g. 'within 30 days', 'in 3 weeks')",
    "TERM_TIME": "Time constraints specifically for termination clauses (e.g., 'with 30 days notice')",
    "PREPOSITION": "Prepositions indicating time constraints ('within', 'with', 'in')",
    "TIME_UNIT": "Time unit denominations ('days', 'months', 'weeks')",
    "NUMBER": "Numeric value (any positive integer, processed dynamically by the PDA)"
}

# Human-readable labels for Terminals for display
TERMINAL_EXAMPLES = {
    "pay": "pay (Verb)",
    "deliver": "deliver (Verb)",
    "maintain": "maintain (Verb)",
    "terminate": "terminate (Verb)",
    "provide": "provide (Verb)",
    "the": "the (Determiner)",
    "a": "a (Determiner)",
    "either": "either (Determiner)",
    "each": "each (Determiner)",
    "both": "both (Determiner)",
    "buyer": "buyer (Noun)",
    "buyer's": "buyer's (Noun)",
    "seller": "seller (Noun)",
    "seller's": "seller's (Noun)",
    "party": "party (Noun)",
    "parties": "parties (Noun)",
    "client": "client (Noun)",
    "provider": "provider (Noun)",
    "contractor": "contractor (Noun)",
    "shall": "shall (Modal Verb)",
    "must": "must (Modal Verb)",
    "will": "will (Modal Verb)",
    "may": "may (Modal Verb)",
    "goods": "goods (Noun)",
    "product": "product (Noun)",
    "agreement": "agreement (Noun)",
    "contract": "contract (Noun)",
    "documents": "documents (Noun)",
    "services": "services (Noun)",
    "information": "information (Noun)",
    "confidentiality": "confidentiality (Noun)",
    "of": "of (Preposition)",
    "within": "within (Preposition)",
    "with": "with (Preposition)",
    "in": "in (Preposition)",
    "days": "days (Time Unit)",
    "months": "months (Time Unit)",
    "weeks": "weeks (Time Unit)",
    "notice": "notice (Noun)",
    "NUMBER": "[Any number/digits, e.g. 15, 30, 45]"
}

def is_non_terminal(symbol):
    """Checks if a grammar symbol is a non-terminal."""
    return symbol in CFG_RULES

def is_terminal(symbol):
    """Checks if a grammar symbol is a terminal."""
    return not is_non_terminal(symbol)
