"""
Vector Store base sur ChromaDB avec embeddings locaux (sentence-transformers).

Pourquoi ces choix techniques ?
- ChromaDB : embedded (pas de serveur), persistant, leger, gratuit.
- sentence-transformers : 100% local, multilingue (FR/EN), gratuit, deterministe.

Pour une mise en production : on basculerait sur Voyage AI (recommande
par Anthropic) ou OpenAI text-embedding-3-small. Mais pour un lab, le local
suffit largement.
"""

from pathlib import Path
from typing import Optional
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions


DEFAULT_DB_PATH = Path(__file__).parent.parent.parent / ".chroma_db"
DEFAULT_COLLECTION = "tprm_knowledge"
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

class VectorStore:
    """Wrapper sur ChromaDB pour le RAG du lab TPRM."""

    def __init__(
        self,
        collection_name: str = DEFAULT_COLLECTION,
        persist_dir: Path = DEFAULT_DB_PATH,
        embedding_model: str = EMBEDDING_MODEL,
    ):
        # === Zone 1 : preparation du dossier de persistance ===
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name

        # === Zone 2 : initialisation du client ChromaDB ===
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=Settings(anonymized_telemetry=False),
        )

        # === Zone 3 : fonction d'embedding (sentence-transformers) ===
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embedding_model
        )

        # === Zone 4 : creation / recuperation de la collection ===
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(self, documents: list[dict]) -> None:
        """
        Ajoute des documents au vector store.

        Args:
            documents: liste de dicts avec cles "id", "text", "metadata" (optionnel).
        """
        if not documents:
            return

        ids = [d["id"] for d in documents]
        texts = [d["text"] for d in documents]
        metadatas = [d.get("metadata", {}) for d in documents]
        # ChromaDB n'accepte pas les metadonnees vides : on met un placeholder
        metadatas = [m if m else {"_": ""} for m in metadatas]

        self.collection.upsert(ids=ids, documents=texts, metadatas=metadatas)

    def search(self, query: str, n: int = 3, where: Optional[dict] = None) -> list[dict]:
        """
        Recherche par similarite semantique.

        Args:
            query: requete en langage naturel (FR ou EN).
            n: nombre de resultats a retourner.
            where: filtre optionnel sur les metadonnees (ex: {"source": "nist_800_53"}).

        Returns:
            Liste de dicts avec "id", "text", "metadata", "distance".
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n,
            where=where,
        )

        out = []
        for i in range(len(results["ids"][0])):
            out.append({
                "id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
        return out

    def count(self) -> int:
        """Retourne le nombre de documents dans la collection."""
        return self.collection.count()

    def clear(self) -> None:
        """Vide la collection (utile pour les tests et la re-ingestion)."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def __repr__(self) -> str:
        return f"<VectorStore collection={self.collection_name} count={self.count()}>"