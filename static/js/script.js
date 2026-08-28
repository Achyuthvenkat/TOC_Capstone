/**
 * PDA-Driven Legal Contract Grammar Validator
 * Client-Side JavaScript Environment
 * 
 * This script initializes general visual behaviors and provides basic helpers
 * for the Context-Free Grammar (CFG) and Pushdown Automaton (PDA) interactive pages.
 */

document.addEventListener("DOMContentLoaded", () => {
    console.log("%c=======================================================", "color: #38bdf8; font-weight: bold;");
    console.log("%c    PDA-Driven Grammar Validator for Legal Drafting   ", "color: #00e5ff; font-weight: bold; font-size: 14px;");
    console.log("%c           Theory of Computation Capstone Project      ", "color: #10b981; font-weight: bold;");
    console.log("%c=======================================================", "color: #38bdf8; font-weight: bold;");
    console.log("Core modules loaded: Tokenizer, CFG Parser, PDA Stack Engine.");
    
    // Auto-fade-in adjustments or visual log initialization
    initializeTransitions();
});

/**
 * Initializes minor page load layout animations.
 */
function initializeTransitions() {
    const cards = document.querySelectorAll(".glass-card");
    cards.forEach((card, index) => {
        card.style.transitionDelay = `${index * 0.05}s`;
    });
}

/**
 * Common Helper: Formats string whitespace.
 */
function cleanWhitespace(str) {
    return str.replace(/\s+/g, " ").trim();
}
