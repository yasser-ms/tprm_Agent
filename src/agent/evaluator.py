"""
Module Evaluator : le cerveau de l'agent TPRM.

Responsabilites :
- Recuperer le contexte pertinent depuis la KB (RAG)
- Construire le prompt avec balisage defensif
- Appeler Claude pour le scoring
- Parser et valider la reponse JSON
- Logger les metriques (tokens, cout)
"""

import json
import re
from dataclasses import dataclass
from typing import Optional
from anthropic import Anthropic

from src.config import get_api_key, get_model
from src.parser.excel_parser import QuestionResponse
from src.rag.vector_store import VectorStore
from src.agent.prompts import SYSTEM_PROMPT, build_user_message


# Prix Sonnet 4.6 en USD par million de tokens (mai 2026)
PRICE_INPUT_PER_MTOK = 3.0
PRICE_OUTPUT_PER_MTOK = 15.0


@dataclass
class EvaluationResult:
    """Resultat d'une evaluation, structure et type."""
    control_id: str
    domain: str
    score: int
    justification: str
    sources_cited: list[str]
    red_flags: list[str]
    human_review_needed: bool
    # Metriques operationnelles
    input_tokens: int
    output_tokens: int
    cost_usd: float

    def to_dict(self) -> dict:
        from dataclasses import asdict
        return asdict(self)


class Evaluator:
    """
    Agent d'evaluation TPRM. Combine RAG + LLM pour scorer une reponse fournisseur.
    """

    def __init__(self, model: Optional[str] = None, temperature: float = 0.2):
        self.client = Anthropic(api_key=get_api_key())
        self.model = model or get_model()
        self.temperature = temperature
        self.vector_store = VectorStore()

    def evaluate(self, qr: QuestionResponse, n_rag_chunks: int = 3) -> EvaluationResult:
        """
        Evalue une question/reponse fournisseur.
        
        Args:
            qr: l'objet QuestionResponse a evaluer.
            n_rag_chunks: nombre de chunks RAG a recuperer (default 3).
        
        Returns:
            EvaluationResult avec score, justification, et metriques.
        """
        # === Etape 1 : Retrieval RAG ===
        rag_results = self.vector_store.search(qr.question, n=n_rag_chunks)
        rag_chunks = [
            {
                "source": r["metadata"]["source"],
                "section": r["metadata"]["section"],
                "text": r["text"],
            }
            for r in rag_results
        ]

        # === Etape 2 : Construction du user message defensif ===
        user_msg = build_user_message(
            question_domain=qr.domain,
            control_id=qr.control_id,
            criticality=qr.criticality,
            question_text=qr.question,
            vendor_response=qr.vendor_response,
            rag_chunks=rag_chunks,
        )

        # === Etape 3 : Appel API Claude ===
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            temperature=self.temperature,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )

        # === Etape 4 : Parsing JSON ===
        raw_output = response.content[0].text
        parsed = self._parse_json_response(raw_output)

        # === Etape 5 : Calcul des metriques ===
        input_toks = response.usage.input_tokens
        output_toks = response.usage.output_tokens
        cost = (input_toks * PRICE_INPUT_PER_MTOK + 
                output_toks * PRICE_OUTPUT_PER_MTOK) / 1_000_000

        return EvaluationResult(
            control_id=qr.control_id,
            domain=qr.domain,
            score=parsed["score"],
            justification=parsed["justification"],
            sources_cited=parsed.get("sources_cited", []),
            red_flags=parsed.get("red_flags", []),
            human_review_needed=parsed.get("human_review_needed", False),
            input_tokens=input_toks,
            output_tokens=output_toks,
            cost_usd=cost,
        )

    @staticmethod
    def _parse_json_response(raw: str) -> dict:
        """
        Parse le JSON renvoye par le LLM, avec robustesse aux preambules
        ou aux fences markdown.
        
        Strategie :
        1. Strip d'eventuels fences markdown
        2. Trouver le premier { et le dernier }
        3. Parser ce qu'il y a entre
        """
        # Retirer les fences markdown si presents
        cleaned = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip())
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)

        # Trouver les bornes JSON
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")

        if first_brace == -1 or last_brace == -1:
            raise ValueError(
                f"Pas de JSON detecte dans la reponse du LLM. Reponse brute :\n{raw}"
            )

        json_str = cleaned[first_brace:last_brace + 1]

        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"JSON invalide retourne par le LLM : {e}\nJSON tente :\n{json_str}"
            )