# PDA-Driven Grammar Validator for Legal Contract Drafting
**Theory of Computation Capstone Project**

A web-based educational legal-contract grammar and structural validation system based on Context-Free Grammar (CFG) and Pushdown Automata (PDA).

---

## 1. Abstract
In computer science, regular languages (Finite Automata) lack the capability to parse languages with nested or matching structures due to their finite memory limit. Legal contracts represent highly structured, stylized sub-languages of natural language, where clauses contain matching noun/verb agreements, modals, direct objects, and time bounds. This capstone project implements a web-based interactive compiler parsing engine. It tokenizes legal drafts and executes a simulated Context-Free Grammar (CFG) converted to a Pushdown Automaton (PDA) with stack operations to demonstrate Theory of Computation (ToC) principles. 

---

## 2. Problem Statement
Legal contract drafting requires extreme precision. Grammatical structural errors—such as missing obligation auxiliaries, incorrect word ordering, or incomplete phrases—can introduce syntax ambiguity. However, general-purpose grammar checkers (like standard spellcheckers) do not evaluate formal domain-specific grammatical layouts. Students studying ToC often struggle to see how theoretical models (like stacks, transitions, and automata) translate into practical tools. There is a need for a modular, visually interactive educational simulator that links legal drafting with CFG production rules and step-by-step stack transition logging.

---

## 3. Objectives
* **Educational Integration**: Bridge theoretical ToC concepts (CFG derivations, PDA configurations, LIFO stack operations) with an interactive web UI.
* **Formal Parser Simulation**: Implement a top-down PDA validation engine using BFS configuration search in Python.
* **Syntax Error Diagnostics**: Leverage the parser stack to detect exactly where parsing fails, identifying the unexpected token and expecting symbols.
* **Correction Suggestions**: Dynamically verify candidate fixes (deletions, insertions, replacements) against the PDA itself to guarantee suggestion accuracy.
* **Dynamic Reporting**: Generate standalone, offline-ready printable validation reports.

---

## 4. Features
* **Dual Input Modes**: Large text editor with syntax highlighting, clear actions, and text file (.txt) upload support.
* **Predefined Test Bench**: Integrated selector featuring standard valid and invalid test cases for live demonstrations.
* **Interactive PDA Simulator**: Visual playground to step through configuration transitions line-by-line, showing active tokens on a tape and current SVG state diagram highlights.
* **Expandable Transition Logs**: Detailed execution tables showing `(State, Input, Stack, Action, Next State)` for every clause validated.
* **Backtracking Suggestion Engine**: Recommends edits and allows single-click application back into the text editor.
* **Academic Theory Dashboard**: Educational slides explaining formal automatas and CFGs using standard mathematical notation.

---

## 5. Technologies Used
* **Frontend**: HTML5, CSS3 (Custom Glassmorphism and @media print styling), JavaScript (ES6+ client routing and simulator tape players).
* **Backend**: Python 3, Flask.
* **Core Validation Engine**: Custom Python parsing and BFS automata logic (no external compiler libraries used, ensuring student-friendly code).

---

## 6. System Architecture
```
  USER
    ↓ (Enters text or uploads file)
  CONTRACT INPUT
    ↓ (Whitespace normalization, sentence segmentation)
  PREPROCESSING & TOKENIZATION
    ↓ (Splits into word/number tokens)
  CLAUSE IDENTIFICATION
    ↓ (Iterates over clauses)
  CFG RULE SELECTION
    ↓ (Initializes top-down PDA)
  PDA VALIDATION ENGINE (BFS configurations search)
    ↓
  +-----------------------+-----------------------+
  | (If Valid)            | (If Invalid)          |
  ↓                       ↓                       |
ACCEPT / VALID          REJECT / INVALID          |
  |                       ↓                       |
  |                     ERROR DETECTION (Find longest match)
  |                       ↓                       |
  |                     CORRECTION SUGGESTIONS (Edit distance candidates)
  |                       ↓                       |
  +-----------------------+-----------------------+
    ↓
  VALIDATION REPORT & USER DASHBOARD
```

---

## 7. Module Descriptions
* **`preprocessing/tokenizer.py`**: Splits contract drafts into individual clauses using punctuation delimiters (`.`, `;`, newlines) and extracts word and number tokens while cleaning punctuation.
* **`grammar/grammar_rules.py`**: Defines the CFG production rules ($V, \Sigma, R, S$) modeling Payment, Delivery, Confidentiality, Termination, and Obligation clauses.
* **`pda/pda_engine.py`**: The core validation engine. Explores configuration states using BFS. If a configuration consumes all tokens and empties the stack, the string is accepted.
* **`pda/simulator.py`**: Extracts the transition sequence steps and stack states from the engine and returns them as serialized data for the frontend playground.
* **`validation/error_detector.py`**: Evaluates failed parsing branches to find the token index that made the most progress, generating detailed diagnostics.
* **`validation/suggestions.py`**: Generates candidates by altering tokens at the failure point, passes them back to the PDA to test validation, and falls back to matching templates if needed.
* **`validation/validator.py`**: Coordinates the entire validation execution from input text to the final report dictionary.

---

## 8. CFG Explanation
The grammar is defined as $G = (V, \Sigma, R, S)$ where $S \to \text{CLAUSE}$. The main clause types are:
* **Payment Clause**: `PAYMENT_CLAUSE → SUBJECT OBLIGATION pay OBJECT TIME | SUBJECT OBLIGATION pay OBJECT`
* **Delivery Clause**: `DELIVERY_CLAUSE → SUBJECT OBLIGATION deliver OBJECT TIME | SUBJECT OBLIGATION deliver OBJECT`
* **Confidentiality Clause**: `CONFIDENTIALITY_CLAUSE → SUBJECT OBLIGATION maintain CONF_OBJECT`
* **Termination Clause**: `TERMINATION_CLAUSE → SUBJECT OBLIGATION terminate OBJECT TERM_TIME | SUBJECT OBLIGATION terminate OBJECT`
* **General Obligation Clause**: `OBLIGATION_CLAUSE → SUBJECT OBLIGATION provide OBJECT`

Auxiliary expansions:
* `SUBJECT → DET SUBJ_NOUN | SUBJ_NOUN`
* `OBJECT → DET OBJ_NOUN | OBJ_NOUN`
* `TIME → PREPOSITION NUMBER TIME_UNIT`

---

## 9. PDA Formal Specification
The simulator represents a Pushdown Automaton:
$$M = (Q, \Sigma, \Gamma, \delta, q_0, S, \{q_{accept}\})$$
* **States ($Q$)**: $\{q_0, q_1, q_{accept}, q_{error}\}$
* **Input Alphabet ($\Sigma$)**: Set of lowercase contract dictionary words.
* **Stack Alphabet ($\Gamma$)**: $\{S, \text{CLAUSE}, \text{PAYMENT\_CLAUSE}, \dots\} \cup \Sigma$

### Transition Mechanism:
1. **Initialize**: $\delta(q_0, \epsilon, \epsilon) \to (q_1, [S])$ (Push start symbol $S$, transition to parsing state $q_1$).
2. **Variable Expansion**: For non-terminal $A \in V$ and rule $A \to \alpha$:
   $\delta(q_1, \epsilon, A) \to (q_1, [\alpha])$ (Pop variable $A$, push production symbols).
3. **Terminal Match**: For terminal $a \in \Sigma$:
   $\delta(q_1, a, a) \to (q_1, \epsilon)$ (Pop matched terminal, consume input token).
4. **Dynamic Match (NUMBER)**: If stack top is `NUMBER` and input is digit:
   $\delta(q_1, \text{digits}, \text{NUMBER}) \to (q_1, \epsilon)$.
5. **Accept**: If input consumed and stack empty:
   $\delta(q_1, \epsilon, \epsilon) \to (q_{accept}, \epsilon)$.
6. **Reject**: If no transition is possible, halt in $q_{error}$.

---

## 10. Installation & Running Locally

### Prerequisites
* Python 3.8 or higher installed.

### Setup Steps
1. Navigate to the `Capstone` project directory.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the automated testing suite to verify engine correct functionality:
   ```bash
   python test_pda.py
   ```
4. Start the local Flask server:
   ```bash
   python app.py
   ```
5. Open your web browser and navigate to:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 11. Test Cases & Expected Results

### Valid Input Cases (ACCEPTED ✓)
1. `"The Buyer shall pay the Seller within 30 days."`
   * *Preprocessed Tokens*: `['The', 'Buyer', 'shall', 'pay', 'the', 'Seller', 'within', '30', 'days']`
   * *PDA Result*: `ACCEPTED`, Grammar Status: `VALID` (Rule: `PAYMENT_CLAUSE`)
2. `"The Seller shall deliver the Goods within 15 days."`
   * *PDA Result*: `ACCEPTED`, Grammar Status: `VALID` (Rule: `DELIVERY_CLAUSE`)
3. `"The Buyer shall provide the required documents."`
   * *PDA Result*: `ACCEPTED`, Grammar Status: `VALID` (Rule: `OBLIGATION_CLAUSE`)

### Invalid Input Cases (REJECTED ✗)
1. `"The Buyer pay the Seller within 30 days."`
   * *Actual Error*: Missing obligation verb (such as "shall", "must", "will") before "pay".
   * *Suggested Correction*: `"The Buyer shall pay the Seller within 30 days."`
2. `"The Seller shall Goods deliver."`
   * *Actual Error*: Expected action verb after obligation, found "Goods".
   * *Suggested Correction*: `"The Seller shall deliver Goods."` (Corrected by swapping misplaced words).
3. `"Buyer shall."`
   * *Actual Error*: Incomplete clause. Expected action verb after "shall".
   * *Suggested Correction*: `"Buyer shall pay the Seller within 30 days."` (Template completion).

---

## 12. Limitations & Future Enhancements
* **Vocabulary Constraints**: The lexical vocabulary is restricted to predefined terms (e.g., specific nouns like *buyer*, *seller*, *goods*). Future work could integrate Part-of-Speech (POS) tagging to dynamicize dictionary size.
* **Linear Clause Parsing**: The system parses independent sentences. Compound clauses (containing conjunctions like *and*, *but*, *unless*) are not currently supported by the simplified CFG.
* **Deterministic Extensions**: Converting the non-deterministic search space to an LL(1) table structure would optimize verification speed for large documents.

---

## 13. Legal Disclaimer
This application is strictly an educational tool demonstrating Theory of Computation concepts (Context-Free Grammar and Pushdown Automata). It performs structural grammar validation only and does not provide legal advice, nor does it determine whether a contract is legally enforceable, compliant, or legally valid.
