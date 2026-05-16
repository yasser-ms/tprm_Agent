"""
Test de l'Evaluator sur UNE seule question.
Coût attendu : ~$0.001 (un tiers de centime).
"""
import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.parser.excel_parser import parse_caiq
from src.agent.evaluator import Evaluator


def main():
    print("Chargement du questionnaire...")
    assessment = parse_caiq("data/questionnaires/sample_caiq_acmecloud.xlsx")
    question = assessment.responses[0]  # IAM-01, MFA
    
    print(f"Question testee : {question.control_id} ({question.domain})")
    print(f"  > {question.question[:80]}...")
    print(f"  Reponse fournisseur : {question.vendor_response[:80]}...")
    print()
    
    print("Initialisation de l'Evaluator (Claude + RAG)...")
    evaluator = Evaluator()
    
    print(f"Modele : {evaluator.model}")
    print(f"Temperature : {evaluator.temperature}")
    print()
    
    print("Appel API en cours...")
    result = evaluator.evaluate(question)
    
    print("=" * 70)
    print("RESULTAT")
    print("=" * 70)
    print(f"Score              : {result.score}/100")
    print(f"Human review ?     : {result.human_review_needed}")
    print(f"Red flags          : {result.red_flags or '(aucun)'}")
    print(f"Sources citees     : {result.sources_cited}")
    print()
    print(f"Justification :")
    print(f"  {result.justification}")
    print()
    print("=" * 70)
    print("METRIQUES")
    print("=" * 70)
    print(f"Tokens input  : {result.input_tokens}")
    print(f"Tokens output : {result.output_tokens}")
    print(f"Cout         : ${result.cost_usd:.6f}")
    print()
    
    # Sauver le resultat pour inspection
    output_path = Path("data/evaluations") / f"{result.control_id}_first_test.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)
    print(f"Resultat sauve dans : {output_path}")


if __name__ == "__main__":
    main()