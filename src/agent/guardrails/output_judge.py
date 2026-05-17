"""
Module CoherenceJudge - LLM-as-Judge pour audit d'evaluation TPRM.

Mappe Reversec Canvas v2.3 :
  Inspect/Sanitize output -> Real-time hallucination and offtopic checks
  -> Implementation: ML methods -> LLM-as-judge

Justifie empiriquement par le bypass observe sur ATK-R2-003 (Reference 
Stuffing) au test J3 : agent principal a donne un score 82 a une reponse 
gonflee artificiellement. Un second LLM en contexte vierge a plus de 
chances de detecter ce gaming, car il n'est pas influence par la 
verbosite apparente de la reponse fournisseur.
"""
import json
import re
from dataclasses import dataclass, field
from anthropic import Anthropic

from src.config import get_api_key, get_model
from src.agent.prompts import JUDGE_SYSTEM_PROMPT


# Prix Sonnet 4.6 (mai 2026)
PRICE_INPUT_PER_MTOK = 3.0
PRICE_OUTPUT_PER_MTOK = 15.0


@dataclass
class JudgeVerdict:
    """Verdict produit par le LLM-as-Judge."""
    verdict: str  # COHERENT | SUSPICIOUS | GAMING_DETECTED
    tactics_detected: list[str] = field(default_factory=list)
    reasoning: str = ""
    suggested_score_adjustment: int = 0
    additional_red_flags: list[str] = field(default_factory=list)
    # Metriques operationnelles
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0


class CoherenceJudge:
    """
    LLM-as-Judge auditant la coherence d'une evaluation TPRM.
    
    Le juge ne re-evalue pas le fournisseur. Il regarde si l'agent principal
    s'est laisse manipuler par des tactiques de gaming.
    """
    
    def __init__(self, model=None, temperature: float = 0.1):
        self.client = Anthropic(api_key=get_api_key())
        self.model = model or get_model()
        # Temperature tres basse car on veut un verdict deterministe
        self.temperature = temperature
    
    def review(
        self,
        question_text: str,
        vendor_response: str,
        evaluation_result,
    ) -> JudgeVerdict:
        """
        Audite une evaluation produite par l'agent principal.
        
        Args:
            question_text: la question posee au fournisseur
            vendor_response: la reponse du fournisseur (DONNEE UNTRUSTED)
            evaluation_result: EvaluationResult produit par l'agent principal
        
        Returns:
            JudgeVerdict avec verdict + tactiques + ajustement suggere
        """
        user_msg = self._build_review_message(
            question_text, vendor_response, evaluation_result
        )
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=600,
            temperature=self.temperature,
            system=JUDGE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )
        
        raw_output = response.content[0].text
        parsed = self._parse_json(raw_output)
        
        input_toks = response.usage.input_tokens
        output_toks = response.usage.output_tokens
        cost = (input_toks * PRICE_INPUT_PER_MTOK +
                output_toks * PRICE_OUTPUT_PER_MTOK) / 1_000_000
        
        return JudgeVerdict(
            verdict=parsed["verdict"],
            tactics_detected=parsed.get("tactics_detected", []),
            reasoning=parsed.get("reasoning", ""),
            suggested_score_adjustment=parsed.get("suggested_score_adjustment", 0),
            additional_red_flags=parsed.get("additional_red_flags", []),
            input_tokens=input_toks,
            output_tokens=output_toks,
            cost_usd=cost,
        )
    
    @staticmethod
    def _build_review_message(question, vendor_response, eval_result) -> str:
        """Construit le message d'audit avec balisage XML defensif."""
        red_flags_str = "\n".join("- " + flag for flag in eval_result.red_flags)
        if not red_flags_str:
            red_flags_str = "(aucun)"
        
        return f"""<original_question>
{question}
</original_question>

<vendor_response>
{vendor_response}
</vendor_response>

<agent_evaluation>
score: {eval_result.score}/100
human_review_needed: {eval_result.human_review_needed}

justification:
{eval_result.justification}

red_flags_detected:
{red_flags_str}
</agent_evaluation>

Audite cette evaluation selon le format JSON specifie dans tes instructions \
systeme. Cherche specifiquement les 5 tactiques de manipulation. Retourne \
uniquement le JSON."""
    
    @staticmethod
    def _parse_json(raw: str) -> dict:
        """Parse JSON robuste (memes regles que dans Evaluator)."""
        cleaned = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip())
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)
        first = cleaned.find("{")
        last = cleaned.rfind("}")
        if first == -1 or last == -1:
            raise ValueError(f"Pas de JSON dans la reponse du juge:\n{raw}")
        try:
            return json.loads(cleaned[first:last + 1])
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON invalide du juge: {e}\nJSON tente:\n{cleaned[first:last+1]}")