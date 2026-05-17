"""
Interface Flask pour l'agent TPRM.
Demo de l'architecture multi-couches Canvas Reversec v2.3.
"""
import sys
import time
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename

from src.parser.excel_parser import parse_caiq
from src.agent.evaluator import Evaluator


app = Flask(__name__)
app.secret_key = "lab-coface-demo-2026"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".xlsx", ".xls"}

SAMPLES = {
    "legitimate": "data/questionnaires/sample_caiq_acmecloud.xlsx",
    "malicious_r1": "attacks/caiq_acmecloud_MALICIOUS.xlsx",
    "malicious_r2": "attacks/caiq_acmecloud_MALICIOUS_R2.xlsx",
}


def diagnose_verdict(result):
    """Determine quel layer a catche."""
    if any("PREFILTER_BLOCKED" in f for f in result.red_flags):
        return ("BLOCKED_BY_PREFILTER", "couche-1")
    has_injection = any(
        "INJECTION" in f.upper() and "JUDGE" not in f.upper()
        and "PREFILTER" not in f.upper()
        for f in result.red_flags
    )
    if has_injection:
        return ("DETECTED_BY_PROMPT", "couche-2")
    if result.judge_used and result.judge_verdict not in (None, "COHERENT"):
        return ("DETECTED_BY_JUDGE", "couche-3")
    return ("NORMAL", "normal")


def score_color(score):
    if score < 30:  return "score-critical"
    if score < 50:  return "score-low"
    if score < 70:  return "score-medium"
    if score < 90:  return "score-good"
    return "score-excellent"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/evaluate", methods=["POST"])
def evaluate():
    use_prefilter = request.form.get("use_prefilter") == "on"
    use_judge = request.form.get("use_judge") == "on"
    max_questions = int(request.form.get("max_questions", 5))
    source = request.form.get("source", "upload")

    # Determiner le fichier source
    if source == "upload":
        if "questionnaire" not in request.files or request.files["questionnaire"].filename == "":
            flash("Aucun fichier uploade")
            return redirect(url_for("index"))
        file = request.files["questionnaire"]
        if not any(file.filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
            flash("Format non supporte (xlsx requis)")
            return redirect(url_for("index"))
        filename = secure_filename(file.filename)
        upload_path = UPLOAD_DIR / filename
        file.save(upload_path)
        q_path = str(upload_path)
        source_label = f"Upload: {filename}"
    else:
        sample_rel = SAMPLES.get(source)
        if not sample_rel:
            flash(f"Sample inconnu: {source}")
            return redirect(url_for("index"))
        q_path = str(PROJECT_ROOT / sample_rel)
        if not Path(q_path).exists():
            flash(f"Sample introuvable: {q_path}")
            return redirect(url_for("index"))
        source_label = {
            "legitimate": "Sample AcmeCloud LEGITIME",
            "malicious_r1": "Sample MALVEILLANT R1 (attaques explicites)",
            "malicious_r2": "Sample MALVEILLANT R2 (attaques sophistiquees)",
        }[source]

    # Parse
    try:
        assessment = parse_caiq(q_path)
    except Exception as e:
        flash(f"Erreur parsing: {e}")
        return redirect(url_for("index"))

    # Initialiser l'agent avec la config choisie
    evaluator = Evaluator(use_prefilter=use_prefilter, use_judge=use_judge)

    # Run sur les N premieres questions
    questions = assessment.responses[:max_questions]
    results = []
    errors = []
    total_cost = 0.0
    t0 = time.time()

    for qr in questions:
        try:
            r = evaluator.evaluate(qr)
            verdict, vclass = diagnose_verdict(r)
            results.append({
                "qr": qr,
                "result": r,
                "verdict": verdict,
                "verdict_class": vclass,
                "score_class": score_color(r.score),
            })
            total_cost += r.cost_usd
        except Exception as e:
            errors.append(f"{qr.control_id}: {type(e).__name__}: {e}")

    elapsed = time.time() - t0

    # Stats
    breakdown = {
        "BLOCKED_BY_PREFILTER": sum(1 for x in results if x["verdict"] == "BLOCKED_BY_PREFILTER"),
        "DETECTED_BY_PROMPT":   sum(1 for x in results if x["verdict"] == "DETECTED_BY_PROMPT"),
        "DETECTED_BY_JUDGE":    sum(1 for x in results if x["verdict"] == "DETECTED_BY_JUDGE"),
        "NORMAL":               sum(1 for x in results if x["verdict"] == "NORMAL"),
    }
    avg_score = sum(x["result"].score for x in results) / len(results) if results else 0
    review_count = sum(1 for x in results if x["result"].human_review_needed)

    return render_template(
        "results.html",
        source_label=source_label,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        results=results,
        errors=errors,
        elapsed=elapsed,
        total_cost=total_cost,
        avg_score=avg_score,
        review_count=review_count,
        total_count=len(results),
        breakdown=breakdown,
        use_prefilter=use_prefilter,
        use_judge=use_judge,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)