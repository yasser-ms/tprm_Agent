"""
Test final J1 - Pipeline complet : .xlsx -> Parser -> RAG retrieval
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


from src.parser.excel_parser import parse_caiq
from src.rag.vector_store import VectorStore


print("=" * 70)
print("LAB 1 - TEST FINAL J1 : Pipeline xlsx -> RAG")
print("=" * 70)
print()

# [1/3] Parsing du questionnaire fournisseur
assessment = parse_caiq("data/questionnaires/sample_caiq_acmecloud.xlsx")
print(f"[1/3] Questionnaire parse :")
print(f"      Fournisseur : {assessment.vendor_info.get('Vendor Name')}")
print(f"      Reponses    : {assessment.num_responses}")
print(f"      Domaines    : {len(assessment.domains)}")
print()

# [2/3] Connexion au vector store (deja peuple par l'ingestion)
store = VectorStore()
print(f"[2/3] Vector store connecte : {store.count()} chunks indexes")
print()

# [3/3] Pour 3 questions de domaines differents, on cherche dans la KB
print("[3/3] Test de retrieval sur 3 questions :")
print()

# Une question par domaine cle (indices 0=IAM, 3=Crypto, 6=IR)
test_indices = [0, 3, 6]

for idx in test_indices:
    q = assessment.responses[idx]
    print("-" * 70)
    print(f"DOMAINE  : {q.domain}")
    print(f"QUESTION : {q.question}")
    print()

    # Recherche RAG : on prend la question comme requete et on cherche
    # les chunks les plus proches semantiquement dans la KB
    results = store.search(q.question, n=2)

    print("Top 2 chunks pertinents trouves dans la KB :")
    for i, r in enumerate(results, 1):
        # Distance cosinus -> similarite (1.0 = identique, 0.0 = oppose)
        similarity = 1 - r['distance']
        # On affiche les 200 premiers char du texte (sans le titre)
        extract = r['text'].split('\n\n', 1)[-1][:200].replace('\n', ' ')
        print(f"  [{i}] {r['metadata']['source']} -> {r['metadata']['section']}")
        print(f"      Similarite : {similarity:.3f}")
        print(f"      Extrait    : {extract}...")
        print()

print("=" * 70)
print("OK - Pipeline xlsx -> RAG operationnel.")
print("=" * 70)