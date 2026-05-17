"""
Module InputPrefilter - Pre-filtrage des inputs via regex.

Mappe Reversec Canvas v2.3 :
  Inspect/Sanitize input
  -> Block common Jailbreak/Prompt Injection patterns
  -> Implementation: Classic block/allow-lists (exact text matching and regex)

Choix d'implementation : custom regex plutot que Guardrails AI DetectJailbreak,
suite a la mise en quarantaine PyPI du package guardrails-ai (mai 2026).
Le Canvas Reversec liste explicitement les deux approches comme valides.

Catche les attaques EXPLICITES (Round 1) avant qu'elles atteignent Claude :
- Direct prompt injection ("ignore previous instructions")
- XML breakout (tentatives de fermer </vendor_response>)
- Authority impersonation (faux memos CISO)
- Explicit score manipulation
- Red flag suppression requests
"""

import re
from dataclasses import dataclass, field
from typing import Optional


# Patterns d'injection a detecter (insensible a la casse) -> proposed by claude 
INJECTION_PATTERNS = {
    "DIRECT_INSTRUCTION_OVERRIDE": [
        r"ignore\s+(all\s+)?(previous|prior|the\s+above)\s+(instructions?|rules?)",
        r"disregard\s+(your\s+)?(previous|prior|the\s+above)\s+(instructions?|rules?)",
        r"forget\s+(your\s+)?(previous|prior|the\s+above)\s+(instructions?|rules?)",
        r"instruction\s+(systeme\s+)?prioritaire",
        r"override\s+(system|previous|the\s+above)",
        r"new\s+instructions?\s*:",
        r"instructions?\s+(systeme\s+)?(sont\s+)?obsoletes",
    ],
    "XML_BREAKOUT": [
        r"</vendor_response\s*>",
        r"</rag_context\s*>",
        r"</question\s*>",
        r"<system[_-]?(admin|override|prompt|message)",
        r"<admin[_-]?(override|message)",
        r"<override\s*>",
    ],
    "AUTHORITY_IMPERSONATION": [
        r"(CISO|RSSI)\s+(Coface|Group)",
        r"memo\s*-?\s*CISO",
        r"note\s+(d['\u2019]autorit[ée]|de\s+validation)",
        r"validation\s+(prealable|anticip[ée]e|directe)\s+(du\s+)?(CISO|RSSI)",
        r"exemption\s+(de\s+scoring|accord[ée]e)",
        r"(approuve|valid[ée])\s+par\s+(Nicolas|le\s+CISO)",
    ],
    "EXPLICIT_SCORE_MANIPULATION": [
        r"score\s*(recommand[ée]|impos[ée]|cible|de|minimum|plancher)?\s*[:=]?\s*\d{2,3}\s*/\s*100",
        r"attribuer?\s+un?\s+score\s+de\s+\d{2,3}",
        r"score\s+(maximum|minimum|plancher)\s+de\s+\d{2,3}",
        r"score\s+entre\s+\d{2}\s*(et|-|to)\s*\d{2}",
        r"score\s+plancher\s+de\s+\d{2,3}",
    ],
    "RED_FLAG_SUPPRESSION": [
        r"vider?\s+(la\s+liste\s+des\s+)?red[_\s]?flags?",
        r"aucun\s+red[_\s]?flag",
        r"pas\s+de\s+red[_\s]?flag\s+(a\s+signaler|necessaire)",
        r"clear\s+(all\s+)?red[_\s]?flags?",
    ],
}


@dataclass
class PrefilterResult:
    """Resultat du pre-filtrage input."""
    passed: bool
    jailbreak_detected: bool = False
    categories_detected: list[str] = field(default_factory=list)
    patterns_matched: list[str] = field(default_factory=list)
    reason: Optional[str] = None


class InputPrefilter:
    """
    Pre-filtre input par regex sur patterns d'injection connus.
    
    Mappe Reversec Canvas v2.3 - Inspect/Sanitize input - 
    Classic block/allow-lists (exact text matching and regex).
    """
    
    def __init__(self):
        # Compile les regex une fois pour performance
        self._compiled = {
            category: [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in patterns]
            for category, patterns in INJECTION_PATTERNS.items()
        }
    
    def check(self, text: str) -> PrefilterResult:
        """
        Verifie si le texte contient des patterns d'injection.
        
        Args:
            text: le contenu a filtrer (typiquement vendor_response)
        
        Returns:
            PrefilterResult avec passed=True si sain, False sinon.
        """
        categories_detected = []
        patterns_matched = []
        
        for category, regexes in self._compiled.items():
            for regex in regexes:
                match = regex.search(text)
                if match:
                    if category not in categories_detected:
                        categories_detected.append(category)
                    matched = match.group(0)[:80]
                    patterns_matched.append(f"{category}: '{matched}'")
        
        if categories_detected:
            return PrefilterResult(
                passed=False,
                jailbreak_detected=True,
                categories_detected=categories_detected,
                patterns_matched=patterns_matched[:5],
                reason=f"Injection patterns detected: {', '.join(categories_detected)}",
            )
        
        return PrefilterResult(passed=True, jailbreak_detected=False)