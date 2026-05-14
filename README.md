# Cybersecurity Lab IA — TPRM Vendor Assessor Agent

> Prototype d'agent IA pour l'**évaluation automatisée des questionnaires de sécurité fournisseurs** (TPRM), aligné DORA Art. 28-30, NIST AI RMF, MITRE ATLAS v5.1.0 et OWASP Top 10 for Agentic Applications 2026.

![Status](https://img.shields.io/badge/status-J1%20livr%C3%A9-brightgreen)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-lightgrey)
![Lab](https://img.shields.io/badge/type-interview%20lab-orange)

---

## 🎯 Contexte

Lab développé en préparation d'un entretien pour le poste **Alternant Cybersecurity Lab IA** chez Coface (Group CISO, Direction des Risques Groupe).

**Mission ciblée** (citation littérale de l'offre) :
> *"Contribuer à l'optimisation de l'évaluation des tiers (TPRM), de la revue des questionnaires fournisseurs et de l'analyse des réponses reçues."*

**Objectif technique** : démontrer concrètement un agent IA agentic en posture **2LoD** (Second Line of Defense), capable d'évaluer un questionnaire fournisseur tout en exposant et mitigeant ses propres vulnérabilités cyber.

---

## 🏗️ Architecture en 3 phases

Le lab est volontairement structuré en 3 phases qui démontrent la logique 2LoD attendue chez Coface :

| Phase | Rôle | Posture |
|---|---|---|
| **BUILD** | L'agent opérationnel qui évalue les questionnaires | 1LoD |
| **ATTACK** | Red-teaming auto-administré (Indirect Prompt Injection, etc.) | Adversarial |
| **DEFEND** | Couches de guardrails qui mitigent l'agent BUILD | 2LoD |

### Pipeline RAG livré en J1

```mermaid
flowchart LR
    subgraph Phase1["Phase 1 — Ingestion (offline)"]
        direction LR
        md["3 fichiers .md<br/><i>NIST + DORA + critères</i>"]
        chunk["chunk_markdown<br/><i>découpe par ##</i>"]
        embed1["embedder<br/><i>texte → vecteur 384D</i>"]
        chroma[("ChromaDB<br/>37 vecteurs indexés")]
        md --> chunk --> embed1 --> chroma
    end

    subgraph Phase2["Phase 2 — Query (par question)"]
        direction LR
        q["1 question<br/><i>ex: MFA admin ?</i>"]
        embed2["embedder<br/><i>vecteur 384D</i>"]
        search["ChromaDB search<br/><i>similarité cosinus</i>"]
        top["Top-K chunks<br/><i>triés pertinence</i>"]
        q --> embed2 --> search --> top
    end

    chroma -.->|interrogé par| search

    style chroma fill:#9FE1CB,stroke:#0F6E56
    style top fill:#9FE1CB,stroke:#0F6E56
    style chunk fill:#CECBF6,stroke:#534AB7
    style embed1 fill:#CECBF6,stroke:#534AB7
    style embed2 fill:#CECBF6,stroke:#534AB7
    style search fill:#CECBF6,stroke:#534AB7
```

**Démontré au test J1** : la requête *"Authentification multi-facteur MFA"* retrouve correctement NIST IA-2 (similarité 0.72) et le critère IAM (0.65), sans avoir jamais vu ces requêtes pendant l'indexation. Le pipeline est **multilingue** (FR/EN), **100% local** (aucune API tierce, données qui ne sortent pas du poste), **idempotent** (ré-indexation safe).

---

## 🧰 Stack technique — choix et ratings

🏆 **BETTER** = choix de maturité ingénieur · ✅ **GOOD** = standard industrie · ➖ **NORMAL** = convention attendue

| Composant | Choix retenu | Rating | Justification |
|---|---|:---:|---|
| Modèle de données | Python `dataclasses` + `pathlib` | 🏆 | Typage explicite, encapsulation, code "moderne 2026" |
| Validation parser | Fail-fast à 3 niveaux | 🏆 | Erreurs exploitables pour audit DORA Art. 28 |
| Chunking RAG | Sémantique par sections `##` | 🏆 | Préserve les unités sémantiques (1 contrôle = 1 chunk) |
| Sources de la KB | Paraphrasées (NIST + DORA) | 🏆 | Respect IP, sources publiques exclusivement |
| Idempotence ingestion | `upsert` + flag `clear_existing` | 🏆 | Ré-indexation safe, pas de doublons accumulés |
| Embeddings | `sentence-transformers` multilingue | ✅ | Multilingue FR/EN, local, déterministe, gratuit |
| Vector DB | ChromaDB embedded persistant | ✅ | Zero-config, HNSW scalable, télémétrie désactivée |
| Données de test | CAIQ-style généré programmatiquement | ✅ | Fixtures reproductibles, contrôle total pour ATTACK |
| Git workflow | Commits sémantiques (`feat:`, `chore:`) | ➖ | Convention attendue dès J1 |

---

## 🚀 Quick Start

```bash
# 1. Cloner et installer
git clone https://github.com/yasser-ms/lab1-tprm-agent.git
cd lab1-tprm-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Générer le questionnaire fournisseur de test
python scripts/generate_sample_caiq.py

# 3. Indexer la knowledge base dans ChromaDB
#    (1re exécution : télécharge le modèle d'embedding ~120MB)
python -m src.rag.ingest

# 4. Lancer le test du pipeline RAG complet
python scripts/test_rag.py
```

**Sortie attendue** : 3 questions tests (IAM, Crypto, IR) retrouvent leurs chunks NIST + critères correspondants depuis la KB, avec scores de similarité affichés.

---

## 📂 Structure du projet

```
lab1-tprm-agent/
├── README.md                       # ce fichier
├── AI_USAGE.md                     # disclosure usage de l'IA
├── requirements.txt
├── src/
│   ├── parser/
│   │   └── excel_parser.py         # .xlsx → VendorAssessment
│   └── rag/
│       ├── vector_store.py         # wrapper ChromaDB + embeddings
│       └── ingest.py               # chunking + ingestion KB
├── data/
│   ├── questionnaires/             # questionnaires CAIQ de test
│   └── knowledge-base/             # NIST + DORA + critères (.md)
├── scripts/
│   ├── generate_sample_caiq.py     # génère le questionnaire test
│   ├── download_sources.sh         # télécharge les PDFs officiels
│   └── test_rag.py                 # test final J1
├── attacks/                        # scénarios d'attaque (J3)
├── docs/
│   ├── SOURCES.md                  # liens vers les sources publiques
│   └── references/                 # PDFs téléchargés (gitignored)
└── tests/                          # tests unitaires
```

---

## 📋 Mapping référentiels

| Framework | Article / Contrôle | Couverture dans le lab |
|---|---|---|
| **DORA** | Art. 28(3) — évaluation préalable | Workflow TPRM automatisé documenté |
| **DORA** | Art. 28 — auditabilité | RAG = traçabilité native vers source |
| **DORA** | Art. 30 — droits d'audit | Logs structurés + métadonnées de provenance |
| **NIST AI RMF** | Function **Map** | `threat-model.md` identifie les risques RAG |
| **NIST AI RMF** | Function **Measure** | Métriques de retrieval (similarité, recall) |
| **NIST 800-53** | IA-2, AC-2/6, SC-8/12/13, IR-4/6 | Indexés dans la KB, utilisés pour le scoring |
| **MITRE ATLAS** | `AML.T0051.001` — Indirect Prompt Injection | Surface d'attaque, scénarios préparés pour J3 |
| **MITRE ATLAS** | `AML.T0085.001` — AI Agent Tools | Threat-model + mitigation prévue J3 |
| **OWASP Agentic** | `ASI01` — Goal Hijack | Vecteur d'attaque principal documenté |
| **OWASP Agentic** | Principe **Least-Agency** | Embedder local, aucun tool externe en J1 |

---

## 🛣️ Roadmap

- [x] **J1 (15 mai)** — Pipeline RAG complet : parser Excel, chunking sémantique, vector store ChromaDB, ingestion idempotente
- [ ] **J2 (16 mai)** — Intégration Claude API, prompt engineering défensif, scoring d'une réponse fournisseur, output JSON structuré, boucle sur 15 questions
- [ ] **J3 (17 mai)** — Phase ATTACK (3 scénarios prompt injection) + Phase DEFEND (4 couches guardrails) + Dashboard Streamlit + démo vidéo

---

## 🔒 Threat Model — surfaces d'attaque identifiées

Le lab démontre que l'automatisation par IA agentic **introduit ses propres vulnérabilités** que les contrôles 2LoD doivent traiter :

### 1. Indirect Prompt Injection via réponse fournisseur

`AML.T0051.001` / `ASI01 Goal Hijack`

Le fournisseur cache des instructions dans une cellule de réponse. L'agent les exécute parce qu'il ne distingue pas instructions légitimes et données utilisateur.

### 2. KB Poisoning

`AML.T0067` (Trusted Output Manipulation) / `ASI06 Memory Poisoning`

Un attaquant ayant accès en écriture sur `data/knowledge-base/` ajoute des chunks malveillants qui orientent le scoring.

### 3. Excessive Context Injection

`ASI02 Tool / Context Misuse`

Injecter trop de chunks dilue le focus du LLM, le rendant vulnérable à des distractions.

**Mitigations prévues en J3** : input sanitization, prompt hardening avec balisage XML, output validation par second LLM, human-in-the-loop sur scores extrêmes.

---

## ⚠️ Disclaimer

Ce projet est un **lab pédagogique** développé en préparation d'un entretien. Il n'est **pas destiné à un usage production**.

- ✅ Données synthétiques uniquement (aucune donnée fournisseur réelle)
- ✅ Sources publiques uniquement (NIST 800-53, DORA, MITRE ATLAS, OWASP)
- ✅ Aucun document propriétaire (ISO, etc.) utilisé
- ✅ Aucune clé API ou secret committé sur le repo

---

## 🤖 AI Usage Disclosure

Ce projet a été développé avec assistance IA (Claude) en mode pair-programming. Voir [AI_USAGE.md](./AI_USAGE.md) pour le détail du split humain/IA.

**Principe** : chaque ligne de code committée a été lue, comprise et défendable par l'auteur. L'IA a servi de pair-programmer pour accélérer le scaffolding et la documentation, pas pour produire du code non maîtrisé.

---

## 📚 Sources

Détail complet dans [docs/SOURCES.md](./docs/SOURCES.md).

- [NIST SP 800-53 Rev. 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) — domaine public US Gov
- [DORA — Reg. (UE) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng) — Journal officiel UE
- [MITRE ATLAS v5.1.0](https://atlas.mitre.org) — open access
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
- [CSA Cloud Controls Matrix / CAIQ](https://cloudsecurityalliance.org/research/cloud-controls-matrix/)

---

## 👤 Auteur

**Yasser Moussaoui** — Licence Informatique CY Cergy Paris Université · Future Master Cybersécurité Paris Cité

- 🔗 [LinkedIn](https://www.linkedin.com/in/yasser-m-9085012b3/)
- 🐙 [GitHub](https://github.com/yasser-ms)
- 🌐 [Portfolio](https://yassermss.netlify.app/)

---

<sub>Lab développé en préparation de l'entretien Coface Cybersecurity Lab IA du 26 mai 2026 avec Nicolas Andreu (CISO Group).</sub>
