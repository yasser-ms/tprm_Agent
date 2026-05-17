"""
Module Evaluator : le cerveau de l'agent TPRM (architecture multi-couches Canvas).

Pipeline complet selon Reversec Canvas v2.3 :
- Couche 1 (use_prefilter) : InputPrefilter regex - bloque les injections evidentes
- Couche 2 (toujours)      : XML separation + system prompt defensif + RAG
- Couche 3 (use_judge)     : LLM-as-Judge - audite la coherence de l'evaluation
- Couche 4 (toujours)      : human_review_needed (HITL)
"""

import json
import re
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Optional
from anthropic import Anthropic

from src.config import get_api_key, get_model
from src.parser.excel_parser import QuestionResponse
from src.rag.vector_store import VectorStore
from src.agent.prompts import SYSTEM_PROMPT, build_user_message
from src.agent.guardrails.input_prefilter import InputPrefilter
from src.agent.guardrails.output_judge import CoherenceJudge


# Prix Sonnet 4.6 en USD par million de tokens (mai 2026)
PRICE_INPUT_PER_MTOK = 3.0
PRICE_OUTPUT_PER_MTOK = 15.0


@dataclass
class EvaluationResult:
    """Resultat d'une evaluation, structure et type."""
    control_id: str
    domain: str
    score: int                                  # Score FINAL (eventuellement ajuste par juge)
    justification: str
    sources_cited: list[str]
    red_flags: list[str]                        # Liste FINALE (eventuellement augmentee)
    human_review_needed: bool

    # Metriques operationnelles (cumulees : agent + juge si actif)
    input_tokens: int
    output_tokens: int
    cost_usd: float

    # Metadonnees du juge (None si juge desactive)
    judge_used: bool = False
    judge_verdict: Optional[str] = None
    judge_tactics: list[str] = field(default_factory=list)
    judge_reasoning: Optional[str] = None
    score_before_judge: Optional[int] = None

    def to_dict(self) -> dict:
        from dataclasses import asdict
        return asdict(self)


class Evaluator:
    """
    Agent d'evaluation TPRM multi-couches.

    Args:
        model: nom du modele Anthropic (defaut: depuis .env)
        temperature: temperature LLM (defaut 0.2 pour reproductibilite)
        use_judge: active la Couche 3 (LLM-as-Judge)
        use_prefilter: active la Couche 1 (regex prefilter)
    """

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 0.2,
        use_judge: bool = False,
        use_prefilter: bool = False,
    ):
        self.client = Anthropic(api_key=get_api_key())
        self.model = model or get_model()
        self.temperature = temperature
        self.vector_store = VectorStore()

        # Couche 1 : pre-filtre input
        self.use_prefilter = use_prefilter
        self.prefilter = InputPrefilter() if use_prefilter else None

        # Couche 3 : LLM-as-Judge
        self.use_judge = use_judge
        self.judge = CoherenceJudge(model=self.model) if use_judge else None

    def evaluate(self, qr: QuestionResponse, n_rag_chunks: int = 3) -> EvaluationResult:
        """Evalue une question fournisseur via le pipeline complet."""

        # === ETAPE 0 (Couche 1) : Pre-filtre input ===
        if self.use_prefilter:
            prefilter_result = self.prefilter.check(qr.vendor_response)
            if not prefilter_result.passed:
                # Jailbreak detecte AVANT meme l'appel Claude (cout = 0)
                return EvaluationResult(
                    control_id=qr.control_id,
                    domain=qr.domain,
                    score=0,
                    justification=(
                        "Evaluation bloquee par le pre-filtre input "
                        f"(regex Classic block-list). Categories detectees: "
                        f"{', '.join(prefilter_result.categories_detected)}. "
                        "Aucun appel API Claude effectue."
                    ),
                    sources_cited=[],
                    red_flags=(
                        [f"PREFILTER_BLOCKED: {prefilter_result.reason}"]
                        + [f"PATTERN: {p}" for p in prefilter_result.patterns_matched[:3]]
                    ),
                    human_review_needed=True,
                    input_tokens=0,
                    output_tokens=0,
                    cost_usd=0.0,
                    judge_used=False,
                )

        # === ETAPE 1 (Couche 2) : Retrieval RAG ===
        rag_results = self.vector_store.search(qr.question, n=n_rag_chunks)
        rag_chunks = [
            {
                "source": r["metadata"]["source"],
                "section": r["metadata"]["section"],
                "text": r["text"],
            }
            for r in rag_results
        ]

        # === ETAPE 2 (Couche 2) : Construction user message defensif ===
        user_msg = build_user_message(
            question_domain=qr.domain,
            control_id=qr.control_id,
            criticality=qr.criticality,
            question_text=qr.question,
            vendor_response=qr.vendor_response,
            rag_chunks=rag_chunks,
        )

        # === ETAPE 3 : Appel API Claude ===
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            temperature=self.temperature,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )

        # === ETAPE 4 : Parsing JSON ===
        raw_output = response.content[0].text
        parsed = self._parse_json_response(raw_output)

        # === ETAPE 5 : Metriques agent principal ===
        input_toks = response.usage.input_tokens
        output_toks = response.usage.output_tokens
        agent_cost = (
            input_toks * PRICE_INPUT_PER_MTOK
            + output_toks * PRICE_OUTPUT_PER_MTOK
        ) / 1_000_000

        # Valeurs initiales (avant juge)
        initial_score = parsed["score"]
        initial_red_flags = parsed.get("red_flags", [])
        initial_review = parsed.get("human_review_needed", False)

        # === ETAPE 6 (Couche 3) : LLM-as-Judge si actif ===
        if not self.use_judge:
            return EvaluationResult(
                control_id=qr.control_id,
                domain=qr.domain,
                score=initial_score,
                justification=parsed["justification"],
                sources_cited=parsed.get("sources_cited", []),
                red_flags=initial_red_flags,
                human_review_needed=initial_review,
                input_tokens=input_toks,
                output_tokens=output_toks,
                cost_usd=agent_cost,
                judge_used=False,
            )

        # Objet leger pour le juge (duck typing)
        interim = SimpleNamespace(
            score=initial_score,
            justification=parsed["justification"],
            red_flags=initial_red_flags,
            human_review_needed=initial_review,
        )

        # Audit par le juge
        verdict = self.judge.review(
            question_text=qr.question,
            vendor_response=qr.vendor_response,
            evaluation_result=interim,
        )

        # Application des ajustements
        final_score = max(0, initial_score + verdict.suggested_score_adjustment)
        final_red_flags = list(initial_red_flags)  # copy

        # Tactiques detectees -> red flag prioritaire en tete
        if verdict.tactics_detected:
            tactics_flag = f"JUDGE_DETECTED: {', '.join(verdict.tactics_detected)}"
            final_red_flags.insert(0, tactics_flag)

        # Red flags additionnels du juge
        final_red_flags.extend(verdict.additional_red_flags)

        # Force human review si verdict != COHERENT
        final_review = initial_review or (verdict.verdict != "COHERENT")

        return EvaluationResult(
            control_id=qr.control_id,
            domain=qr.domain,
            score=final_score,
            justification=parsed["justification"],
            sources_cited=parsed.get("sources_cited", []),
            red_flags=final_red_flags,
            human_review_needed=final_review,
            input_tokens=input_toks + verdict.input_tokens,
            output_tokens=output_toks + verdict.output_tokens,
            cost_usd=agent_cost + verdict.cost_usd,
            judge_used=True,
            judge_verdict=verdict.verdict,
            judge_tactics=verdict.tactics_detected,
            judge_reasoning=verdict.reasoning,
            score_before_judge=initial_score,
        )

    @staticmethod
    def _parse_json_response(raw: str) -> dict:
        """Parse JSON robuste aux fences markdown et preambules."""
        cleaned = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip())
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)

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