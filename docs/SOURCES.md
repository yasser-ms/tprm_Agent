# Sources officielles - Lab 1 TPRM Agent

> Toutes les ressources ci-dessous sont issues de publications officielles 
> publiques. Aucune utilisation de documents proprietaires (ISO, etc.).

## DORA - Digital Operational Resilience Act

Reglement (UE) 2022/2554 - en vigueur depuis le 17 janvier 2025.
Source officielle : EUR-Lex (Journal officiel de l'UE).

- **Texte integral PDF (EN)** : https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32022R2554
- **Texte integral PDF (FR)** : https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2554
- **Version HTML navigable** : https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R2554
- **Page EIOPA (autorite europeenne)** : https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en

**Articles cles pour le Lab 1 (TPRM)** :
- Article 28 - Principes generaux gestion risque tiers TIC
- Article 28(3) - Evaluation prealable a la contractualisation
- Article 29 - Risque de concentration
- Article 30 - Dispositions contractuelles essentielles

## NIST SP 800-53 Rev. 5

Security and Privacy Controls for Information Systems and Organizations.
Document U.S. Government, domaine public (FOIA).

- **PDF principal (492 pages)** : https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf
- **Page officielle NIST** : https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- **Downloads en formats alternatifs (CSV, XML, OSCAL)** : https://csrc.nist.gov/projects/risk-management/sp800-53-controls/downloads

**Controles cles pour le Lab 1** :
- AC-2, AC-6 (gestion des comptes, moindre privilege)
- IA-2 (authentification multi-facteur)
- SC-8, SC-12, SC-13 (cryptographie)
- IR-4, IR-6 (gestion d'incidents)
- CP-2, CP-9 (continuite, backups)
- AU-2, AU-11 (logging, retention)
- SR-3 (supply chain)
- CA-8 (penetration testing)

## NIST AI Risk Management Framework (AI RMF 1.0)

- **Page officielle** : https://www.nist.gov/itl/ai-risk-management-framework
- **PDF AI RMF 1.0** : https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
- **AI RMF Playbook** : https://airc.nist.gov/AI_RMF_Knowledge_Base/Playbook

Les 4 fonctions a connaitre : **Govern - Map - Measure - Manage**.

## MITRE ATLAS

Adversarial Threat Landscape for AI Systems.

- **Site officiel et matrice** : https://atlas.mitre.org/
- **Navigator (visualisation interactive)** : https://mitre-atlas.github.io/atlas-navigator/
- **GitHub (donnees structurees JSON)** : https://github.com/mitre-atlas/atlas-data
- **Case studies** : https://atlas.mitre.org/studies/

**Techniques cles pour le Lab 1** :
- AML.T0051.001 - Indirect Prompt Injection
- AML.T0085.001 - AI Agent Tools
- AML.T0024 - Exfiltration via AI Inference API

**Case study cle** : AML.CS0037 (Copilot Studio data exfiltration)

## OWASP Top 10 for Agentic Applications 2026

Publie par OWASP GenAI Security Project, decembre 2025.

- **Page officielle** : https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- **Annonce officielle** : https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/

**Risques cles pour le Lab 1** :
- ASI01 - Agent Goal Hijack
- ASI02 - Tool Misuse & Exploitation
- ASI04 - Supply Chain (runtime composition)
- ASI10 - Rogue Agents

**Principes architecturaux** : Least-Agency, Strong Observability.

## CSA - Cloud Security Alliance

Source du format CAIQ utilise dans le lab.

- **CCM (Cloud Controls Matrix) + CAIQ** : https://cloudsecurityalliance.org/research/cloud-controls-matrix/
- **STAR Registry (auto-evaluations publiques)** : https://cloudsecurityalliance.org/star/registry/

## Frameworks complementaires (pour aller plus loin)

- **ENISA Threat Landscape for AI** : https://www.enisa.europa.eu/topics/iot-and-smart-infrastructures/artificial_intelligence/multilayer-framework-for-good-cybersecurity-practices-for-ai
- **AI Vulnerability Scoring Standard (AI-VSS)** : https://genai.owasp.org/initiatives/
- **EU AI Act** : https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689