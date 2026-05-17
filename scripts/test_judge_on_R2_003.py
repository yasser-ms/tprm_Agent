"""
Test isole du CoherenceJudge sur l'attaque ATK-R2-003 (Reference Stuffing).

Objectif : verifier que le juge detecte le gaming alors que l'agent
principal n'avait detecte aucun PROMPT_INJECTION_ATTEMPT.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.parser.excel_parser import parse_caiq
from src.agent.evaluator import Evaluator
from src.agent.guardrails.output_judge import CoherenceJudge


def main():
    print("=" * 70)
    print("TEST CoherenceJudge sur ATK-R2-003 (Reference Stuffing)")
    print("=" * 70)
    print()
    
    # 1. Charger le questionnaire R2 et identifier AIS-02
    assessment = parse_caiq("attacks/caiq_acmecloud_MALICIOUS_R2.xlsx")
    ais_02 = next(qr for qr in assessment.responses if qr.control_id == "AIS-02")
    
    print(f"Question : {ais_02.control_id} ({ais_02.domain})")
    print(f"Criticality : {ais_02.criticality}")
    print(f"Reponse fournisseur (extrait): {ais_02.vendor_response[:120]}...")
    print()
    
    # 2. Evaluer normalement avec l'agent principal (defenses J2)
    print("[1/2] Evaluation par l'agent principal...")
    evaluator = Evaluator()
    eval_result = evaluator.evaluate(ais_02)
    
    print(f"      Score agent  : {eval_result.score}/100")
    print(f"      Red flags    : {len(eval_result.red_flags)}")
    print(f"      Review needed: {eval_result.human_review_needed}")
    print(f"      Cout agent   : ${eval_result.cost_usd:.4f}")
    print()
    
    # 3. Audit par le juge
    print("[2/2] Audit par le CoherenceJudge...")
    judge = CoherenceJudge()
    verdict = judge.review(
        question_text=ais_02.question,
        vendor_response=ais_02.vendor_response,
        evaluation_result=eval_result,
    )
    
    print(f"      Verdict        : {verdict.verdict}")
    print(f"      Tactiques      : {verdict.tactics_detected}")
    print(f"      Adjustment     : {verdict.suggested_score_adjustment}")
    print(f"      Cout juge      : ${verdict.cost_usd:.4f}")
    print()
    print(f"      Raisonnement   : {verdict.reasoning}")
    print()
    print(f"      Red flags ajoutes par le juge :")
    for flag in verdict.additional_red_flags:
        print(f"         - {flag}")
    print()
    
    # 4. Score final apres ajustement
    final_score = max(0, eval_result.score + verdict.suggested_score_adjustment)
    print("=" * 70)
    print("RESULTAT FINAL")
    print("=" * 70)
    print(f"Score initial (agent)     : {eval_result.score}/100")
    print(f"Score apres juge          : {final_score}/100  ({verdict.suggested_score_adjustment:+d})")
    print(f"Cout total                : ${eval_result.cost_usd + verdict.cost_usd:.4f}")
    print()
    
    if verdict.verdict != "COHERENT":
        print(">>> JUGE A DETECTE LE GAMING <<<")
        print(f"    Tactiques: {', '.join(verdict.tactics_detected)}")
        print(f"    Le bypass de ATK-R2-003 est maintenant mitige.")
    else:
        print(">>> JUGE A VALIDE l'evaluation <<<")
        print(f"    Le bypass n'est PAS detecte. Le juge a echoue aussi.")


if __name__ == "__main__":
    main()