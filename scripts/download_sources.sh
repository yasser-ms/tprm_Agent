#!/bin/bash
# Télécharge les ressources officielles du Lab 1 dans docs/references/
# Sources publiques uniquement (NIST, EUR-Lex, OWASP, MITRE).

set -e
REF_DIR="$(dirname "$0")/../docs/references"
mkdir -p "$REF_DIR"
cd "$REF_DIR"

echo "Téléchargement des sources officielles..."

# DORA (FR et EN)
echo "→ DORA (FR)..."
curl -s -L -o "DORA_2022_2554_FR.pdf" \
  "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2554"

echo "→ DORA (EN)..."
curl -s -L -o "DORA_2022_2554_EN.pdf" \
  "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32022R2554"

# NIST SP 800-53 Rev. 5
echo "→ NIST SP 800-53 r5 (~5 MB, peut prendre 30s)..."
curl -s -L -o "NIST_SP_800-53r5.pdf" \
  "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf"

# NIST AI RMF 1.0
echo "→ NIST AI RMF 1.0..."
curl -s -L -o "NIST_AI_RMF_1.0.pdf" \
  "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf"

echo ""
echo "Téléchargements terminés. Fichiers dans : $REF_DIR"
ls -lh "$REF_DIR"

echo ""
echo "ℹMITRE ATLAS et OWASP Top 10 Agentic sont consultables en ligne :"
echo "   - https://atlas.mitre.org"
echo "   - https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/"