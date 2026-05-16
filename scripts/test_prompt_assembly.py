"""
Test de l'assemblage du prompt - SANS appel API.
Permet de verifier visuellement la structure avant de payer pour des tokens.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agent.prompts import SYSTEM_PROMPT, build_user_message
from src.parser.excel_parser import parse_caiq
from src.rag.vector_store import VectorStore


def main():
    # Charger une vraie question
    assessment = parse_caiq("data/questionnaires/sample_caiq_acmecloud.xlsx")
    q = assessment.responses[0]  # 1ere question (IAM)
    
    # Récupérer le contexte RAG
    store = VectorStore()
    rag_results = store.search(q.question, n=2)
    rag_chunks = [
        {
            "source": r["metadata"]["source"],
            "section": r["metadata"]["section"],
            "text": r["text"],
        }
        for r in rag_results
    ]
    
    # Assembler le user message
    user_msg = build_user_message(
        question_domain=q.domain,
        control_id=q.control_id,
        criticality=q.criticality,
        question_text=q.question,
        vendor_response=q.vendor_response,
        rag_chunks=rag_chunks,
    )
    
    # Afficher les 2 messages tels qu'ils seraient envoyes
    print("=" * 70)
    print("SYSTEM PROMPT (trusted, instructions de l'agent)")
    print("=" * 70)
    print(SYSTEM_PROMPT)
    print()
    print("=" * 70)
    print("USER MESSAGE (donnees a evaluer, dont vendor_response UNTRUSTED)")
    print("=" * 70)
    print(user_msg)
    print()
    print("=" * 70)
    print(f"Tokens approximatifs : "
          f"system ~{len(SYSTEM_PROMPT)//4}, user ~{len(user_msg)//4}")


if __name__ == "__main__":
    main()