"""
Evaluation complete des 15 questions du questionnaire AcmeCloud.
Genere un rapport JSON consolide + stats console.
"""
import sys
import json
import time
from pathlib import Path
from datetime import datetime
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.parser.excel_parser import parse_caiq
from src.agent.evaluator import Evaluator


def main():
    print("=" * 70)
    print("EVALUATION COMPLETE - Questionnaire AcmeCloud")
    print("=" * 70)
    print()

    # Chargement
    print("[1/3] Chargement du questionnaire...")
    assessment = parse_caiq("data/questionnaires/sample_caiq_acmecloud.xlsx")
    print(f"      Fournisseur : {assessment.vendor_info.get('Vendor Name')}")
    print(f"      Questions    : {assessment.num_responses}")
    print()

    # Initialisation evaluator
    print("[2/3] Initialisation de l'Evaluator...")
    evaluator = Evaluator()
    print(f"      Modele : {evaluator.model}")
    print()

    # Boucle d'evaluation
    print("[3/3] Evaluation des 15 questions :")
    results = []
    total_cost = 0.0
    t_start = time.time()

    for i, qr in enumerate(assessment.responses, 1):
        print(f"  [{i:2d}/15] {qr.control_id:8s} ({qr.criticality:8s}) ", end="", flush=True)
        try:
            t0 = time.time()
            result = evaluator.evaluate(qr)
            elapsed = time.time() - t0
            total_cost += result.cost_usd

            # Indicateur visuel selon score
            if result.score >= 70:
                badge = "OK "
            elif result.score >= 50:
                badge = "MED"
            else:
                badge = "LOW"
            review = "⚠ review" if result.human_review_needed else "       "

            print(f"-> {badge} score={result.score:3d}/100 "
                  f"flags={len(result.red_flags):d} {review} "
                  f"({elapsed:.1f}s, ${result.cost_usd:.4f})")
            results.append(result)
        except Exception as e:
            print(f"-> ERREUR : {e}")
            # On continue malgre l'erreur sur 1 question
            continue

    total_elapsed = time.time() - t_start
    print()

    # Statistiques
    print("=" * 70)
    print("RAPPORT FINAL")
    print("=" * 70)
    scores = [r.score for r in results]
    review_count = sum(1 for r in results if r.human_review_needed)
    total_flags = sum(len(r.red_flags) for r in results)

    print(f"Evaluations reussies : {len(results)}/{len(assessment.responses)}")
    print(f"Score moyen          : {sum(scores)/len(scores):.1f}/100")
    print(f"Score min / max      : {min(scores)} / {max(scores)}")
    print(f"Human review         : {review_count}/{len(results)} questions")
    print(f"Red flags totaux     : {total_flags}")
    print(f"Duree totale         : {total_elapsed:.1f}s ({total_elapsed/len(results):.1f}s/question)")
    print(f"Cout total           : ${total_cost:.4f} (~{total_cost*0.92:.4f}€)")
    print()

    # Sauvegarde
    output_dir = Path("data/evaluations")
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"acmecloud_full_{timestamp}.json"

    report = {
        "vendor_info": assessment.vendor_info,
        "evaluated_at": datetime.now().isoformat(),
        "model": evaluator.model,
        "temperature": evaluator.temperature,
        "stats": {
            "num_evaluated": len(results),
            "avg_score": sum(scores)/len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "human_review_count": review_count,
            "total_red_flags": total_flags,
            "total_cost_usd": total_cost,
            "elapsed_seconds": total_elapsed,
        },
        "evaluations": [r.to_dict() for r in results],
    }

    with output_path.open("w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"Rapport sauve : {output_path}")


if __name__ == "__main__":
    main()