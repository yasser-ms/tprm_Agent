"""
Ingestion des documents Markdown de la knowledge base dans le vector store.

Strategie de chunking : decoupe par section Markdown (## headers) pour
preserver le contexte semantique. Chaque chunk garde son origine en metadata.
"""

import re
from pathlib import Path
from src.rag.vector_store import VectorStore


KB_DIR = Path(__file__).parent.parent.parent / "data" / "knowledge-base"


def chunk_markdown(content: str) -> list[tuple[str, str]]:
    """
    Decoupe un document Markdown en chunks par section (## header).

    Args:
        content: contenu brut du fichier .md.

    Returns:
        Liste de tuples (section_title, section_content).
    """
    # Regex : capture les lignes commencant par "## " (header de niveau 2)
    pattern = re.compile(r"^##\s+(.+)$", re.MULTILINE)
    matches = list(pattern.finditer(content))

    chunks = []
    for i, match in enumerate(matches):
        title = match.group(1).strip()
        # Le contenu va de la fin du header courant au debut du suivant
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        body = content[start:end].strip()
        if body:
            chunks.append((title, body))

    return chunks

def ingest_knowledge_base(
    kb_dir: Path = KB_DIR,
    store: VectorStore | None = None,
    clear_existing: bool = True,
) -> VectorStore:
    """
    Ingere tous les fichiers .md du dossier knowledge-base.

    Args:
        kb_dir: dossier source contenant les .md.
        store: VectorStore (cree si None).
        clear_existing: si True, vide le store avant ingestion (evite les doublons).

    Returns:
        Le VectorStore peuple, pret a etre interroge.
    """
    if store is None:
        store = VectorStore()

    if clear_existing:
        store.clear()

    # === Decouverte des fichiers ===
    md_files = sorted(kb_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"Aucun .md trouve dans {kb_dir}")

    # === Chunking + preparation des documents ===
    documents = []
    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8")
        chunks = chunk_markdown(content)
        source = md_file.stem  # ex: "nist_800_53_extracts"

        for idx, (title, body) in enumerate(chunks):
            # Genere un slug a partir du titre pour des IDs lisibles
            slug = re.sub(r'[^a-z0-9]+', '_', title.lower())[:40]
            doc_id = f"{source}__{idx:03d}__{slug}"

            # On inclut le titre dans le texte indexe pour booster la pertinence
            full_text = f"## {title}\n\n{body}"

            documents.append({
                "id": doc_id,
                "text": full_text,
                "metadata": {
                    "source": source,
                    "section": title,
                    "chunk_index": idx,
                },
            })

    # === Insertion en bulk ===
    store.add_documents(documents)
    return store


if __name__ == "__main__":
    from collections import Counter

    print("Ingestion de la knowledge base...")
    store = ingest_knowledge_base()
    print(f"OK : {store}")

    # Recap par source
    all_docs = store.collection.get()
    sources = Counter(m["source"] for m in all_docs["metadatas"])
    print(f"\nDocuments par source :")
    for src, n in sources.most_common():
        print(f"  - {src}: {n} chunks")