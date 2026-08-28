import uuid
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response
from validation.validator import validate_contract_text
from pda.simulator import get_simulation_steps
from grammar.grammar_rules import CFG_RULES, NON_TERMINAL_DESCRIPTIONS, TERMINAL_EXAMPLES

app = Flask(__name__)
app.secret_key = "pda_driven_grammar_validator_secret_key"

# In-memory database of contract validation reports
REPORTS_DATABASE = {}

@app.route("/")
def index():
    """Renders the academic Home page with project overview, goals, and disclaimer."""
    return render_template("index.html")

@app.route("/validate", methods=["GET", "POST"])
def validate():
    """
    Renders the Validate page. Handles text input and file upload submissions,
    runs the validation engine, and saves report summaries in memory.
    """
    error_msg = None
    report_id = request.args.get("report_id")
    report = None
    
    if report_id and report_id in REPORTS_DATABASE:
        report = REPORTS_DATABASE[report_id]

    if request.method == "POST":
        contract_text = ""
        
        # Check if text is entered or file is uploaded
        if "contract_text" in request.form and request.form["contract_text"].strip():
            contract_text = request.form["contract_text"]
        elif "contract_file" in request.files:
            uploaded_file = request.files["contract_file"]
            if uploaded_file and uploaded_file.filename != "":
                if not uploaded_file.filename.lower().endswith(".txt"):
                    error_msg = "Unsupported file type. Please upload a standard text file (.txt)."
                else:
                    try:
                        contract_text = uploaded_file.read().decode("utf-8", errors="ignore")
                        if not contract_text.strip():
                            error_msg = "The uploaded file is empty."
                    except Exception as e:
                        error_msg = f"Error reading file: {str(e)}"
            else:
                error_msg = "Please enter contract text or select a valid text file to upload."
        else:
            error_msg = "Please enter contract text or upload a file."

        if not error_msg and not contract_text.strip():
            error_msg = "Contract text cannot be empty."

        if not error_msg:
            # Check length to prevent crash on excessively large inputs
            if len(contract_text) > 100000:
                error_msg = "Input contract is too long (limit: 100KB)."
            else:
                try:
                    # Run validation
                    report_data = validate_contract_text(contract_text)
                    
                    # Generate ID and save
                    new_id = f"rep_{uuid.uuid4().hex[:8]}"
                    report_data["id"] = new_id
                    report_data["text"] = contract_text
                    
                    REPORTS_DATABASE[new_id] = report_data
                    
                    # Clean up old reports if database grows too large (keep last 50)
                    if len(REPORTS_DATABASE) > 50:
                        oldest_key = list(REPORTS_DATABASE.keys())[0]
                        REPORTS_DATABASE.pop(oldest_key)
                        
                    return redirect(url_for("validate", report_id=new_id))
                except Exception as e:
                    error_msg = f"An unexpected error occurred during validation: {str(e)}"

    return render_template("validate.html", report=report, error=error_msg)

@app.route("/report/<report_id>")
def report(report_id):
    """Renders a standalone printable validation report."""
    if report_id not in REPORTS_DATABASE:
        return redirect(url_for("validate"))
    
    report_data = REPORTS_DATABASE[report_id]
    return render_template("report.html", report=report_data)

@app.route("/report/<report_id>/download")
def download_report(report_id):
    """Generates a downloadable HTML version of the validation report."""
    if report_id not in REPORTS_DATABASE:
        return "Report not found", 404
        
    report_data = REPORTS_DATABASE[report_id]
    
    # Render report to string
    rendered_html = render_template("report.html", report=report_data, download_mode=True)
    
    # Return as downloadable file attachment
    response = Response(rendered_html, mimetype="text/html")
    response.headers["Content-Disposition"] = f"attachment; filename=Contract_Validation_Report_{report_id}.html"
    return response

@app.route("/grammar")
def grammar():
    """Renders the Grammar Rules page, detailing terminals, non-terminals, and CFG productions."""
    return render_template("grammar.html", 
                           rules=CFG_RULES, 
                           non_terminal_desc=NON_TERMINAL_DESCRIPTIONS, 
                           terminal_examples=TERMINAL_EXAMPLES)

@app.route("/pda")
def pda():
    """Renders the PDA Simulator playground for stepping through transitions."""
    return render_template("pda.html")

@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    """API endpoint to run a PDA simulation on a single clause, returning steps for the JS player."""
    data = request.get_json() or {}
    clause = data.get("clause", "").strip()
    
    if not clause:
        return jsonify({"error": "Clause text is required."}), 400
        
    if len(clause) > 500:
        return jsonify({"error": "Clause text exceeds length limit for simulator (500 chars)."}), 400
        
    try:
        sim_data = get_simulation_steps(clause)
        return jsonify(sim_data)
    except Exception as e:
        return jsonify({"error": f"Simulation failed: {str(e)}"}), 500

@app.route("/about")
def about():
    """Renders the project theory documentation and references page."""
    return render_template("about.html")

# Global error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template("index.html", error="Page not found. Redirected to Home."), 404

@app.errorhandler(500)
def server_error(e):
    return "An internal server error occurred. Please contact the administrator.", 500

if __name__ == "__main__":
    app.run(debug=True)
