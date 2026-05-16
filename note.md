# Notes d'apprentissage — Jour 1 (RAG & IA)

> **Date** : 15 mai 2026
> **Contexte** : 1er jour de code IA/RAG dans ma vie. Préparation du lab Coface.
> **But de ces notes** : avoir une référence pour me souvenir de ce que j'ai appris, et pouvoir y revenir avant l'entretien (et pour mes futurs projets).

---

## 🎯 Ce que j'ai construit aujourd'hui

Un **pipeline RAG fonctionnel** qui :
1. Lit un questionnaire fournisseur Excel (.xlsx)
2. Indexe une knowledge base (NIST + DORA + critères) dans une base vectorielle
3. Pour une question donnée, retrouve les passages pertinents de la KB

**Stack** : Python 3.13 · openpyxl · ChromaDB · sentence-transformers · LangChain (à venir J2)

**Test final J1** : sur 3 questions (IAM, Crypto, IR), le RAG retrouve les bons chunks pour 2 sur 3. La crypto échoue → c'est en fait une leçon importante (voir chapitre 9).

---

## 📑 Table des matières

1. [Setup d'un projet Python pro](#1)
2. [Python moderne : dataclasses & pathlib](#2)
3. [Parser un fichier Excel](#3)
4. [Le concept du RAG](#4)
5. [Les embeddings — la magie expliquée](#5)
6. [ChromaDB : la base vectorielle](#6)
7. [Similarité cosinus & retrieval](#7)
8. [Le chunking](#8)
9. [Les limites observées](#9)
10. [Le monde cyber autour du lab](#10)
11. [Glossaire](#glossaire)
12. [Questions de révision](#révision)

---

<a id="1"></a>
## 1. Setup d'un projet Python pro

### Les commandes essentielles

```bash
# Créer un environnement virtuel isolé
python -m venv .venv

# L'activer (prompt change : (.venv) apparaît)
source .venv/bin/activate

# Installer des libs depuis un fichier
pip install -r requirements.txt
```

### Pourquoi `.venv` ?

Sans environnement virtuel, `pip install` installe les libs dans le Python système. Conséquence : tous les projets partagent les mêmes versions de libs, et un projet peut casser un autre. Avec `.venv`, **chaque projet a ses propres libs**.

### Structure recommandée d'un projet Python

```
mon-projet/
├── README.md
├── requirements.txt
├── .gitignore                  # .venv, .chroma_db, .env...
├── src/                        # Code source (modules importables)
│   ├── __init__.py
│   └── module1/
│       └── __init__.py
├── scripts/                    # Scripts utilitaires (génération, tests)
├── data/                       # Données d'entrée
├── tests/                      # Tests unitaires
└── docs/                       # Documentation
```

### ⚠️ Le piège du `sys.path` (erreur que j'ai eue)

Si je lance `python scripts/test_rag.py`, Python ne trouve pas `src.parser` parce que **scripts/ n'est pas dans le path Python**. Solution rapide à mettre en tête du script :

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

Cela ajoute la racine du projet au path. **Quick fix pour les labs**. En prod, on ferait un `pyproject.toml` + `pip install -e .`.

### Workflow Git de base

```bash
git init                                    # 1 fois au début
git add fichier.py
git status                                  # voir ce qui va être commité
git commit -m "feat: description"
git log --oneline                           # voir l'historique
```

**Convention de commit** que j'utilise :
- `feat:` — nouvelle feature
- `fix:` — correction de bug
- `chore:` — maintenance (setup, deps)
- `docs:` — documentation

---

<a id="2"></a>
## 2. Python moderne : dataclasses & pathlib

### Les `dataclasses`

Avant Python 3.7, pour faire une classe-conteneur on écrivait :

```python
class QuestionResponse:
    def __init__(self, domain, control_id, question, response):
        self.domain = domain
        self.control_id = control_id
        self.question = question
        self.response = response
    
    def __repr__(self):
        return f"QuestionResponse(domain={self.domain}, ...)"
    
    def __eq__(self, other):
        return self.domain == other.domain and ...
```

20 lignes de boilerplate. Avec `dataclass` :

```python
from dataclasses import dataclass

@dataclass
class QuestionResponse:
    domain: str
    control_id: str
    question: str
    response: str
```

Python génère `__init__`, `__repr__`, `__eq__` tout seul. **5 lignes, lisible, typé.**

### Les `@property`

Permettent qu'une méthode soit appelée comme un attribut :

```python
@property
def num_responses(self) -> int:
    return len(self.responses)

# Utilisation :
assessment.num_responses    # PAS de parenthèses
```

**Règle** :
- `@property` → "valeur calculée sans paramètre" → écriture comme un attribut
- Méthode normale → "action avec paramètre" → écriture avec parenthèses

### `pathlib.Path` (pas plus d'`os.path` !)

```python
from pathlib import Path

# Création :
p = Path("data/questionnaires/sample.xlsx")

# Opérations utiles :
p.exists()                  # bool
p.parent                    # le dossier parent (Path)
p.stem                      # nom sans extension : "sample"
p.suffix                    # ".xlsx"
p.mkdir(parents=True, exist_ok=True)   # créer le dossier, OK s'il existe
p.read_text(encoding="utf-8")          # lire un fichier texte
p.glob("*.md")                          # itérer les .md du dossier
```

**Avantage** : ça marche sur Linux/Mac/Windows automatiquement (slash vs backslash).

### Type hints

```python
def parse_caiq(file_path: str | Path) -> VendorAssessment:
    """Type hint dans la signature."""
    ...
```

Python ne **vérifie pas** les types à l'exécution. Mais :
- L'IDE auto-complète mieux
- Les outils comme `mypy` peuvent les vérifier statiquement
- La doc est dans le code

---

<a id="3"></a>
## 3. Parser un fichier Excel

### openpyxl en pratique

```python
from openpyxl import load_workbook

wb = load_workbook("fichier.xlsx", data_only=True)   # ⚠️ data_only !
sheet_names = wb.sheetnames                          # liste des onglets
ws = wb["Nom de l'onglet"]                          # un onglet

# Itérer sur les lignes (à partir de la ligne 2 pour skipper header)
for row in ws.iter_rows(min_row=2, values_only=True):
    cell_a, cell_b, cell_c = row[:3]
    # row contient les VALEURS (pas les objets Cell), grâce à values_only
```

**Le piège `data_only=True`** : sans ce flag, openpyxl te rend les **formules** (`=A1+B1`) au lieu des **valeurs calculées**. Toujours mettre `data_only=True` pour lire des données.

### Principe de validation : fail-fast

```python
def parse_caiq(file_path: str | Path) -> VendorAssessment:
    file_path = Path(file_path)
    
    # ⚠️ Validation niveau 1 : le fichier existe ?
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")
    
    wb = load_workbook(file_path, data_only=True)
    
    # ⚠️ Validation niveau 2 : l'onglet attendu existe ?
    if "CAIQ Response" not in wb.sheetnames:
        raise ValueError(f"Onglet manquant. Trouvés : {wb.sheetnames}")
    
    # ⚠️ Validation niveau 3 : les headers sont bons ?
    headers = [cell.value for cell in ws[1]]
    if headers != expected:
        raise ValueError(f"Headers invalides : {headers}")
    
    # Maintenant on peut parser tranquille
    ...
```

**Principe "fail-fast"** : on plante **explicitement** dès qu'on détecte un problème, avec un message **exploitable**. Mauvais code : plante avec une erreur cryptique 50 lignes plus loin. Bon code : plante immédiatement avec "Headers invalides, attendu X trouvé Y".

---

<a id="4"></a>
## 4. Le concept du RAG (Retrieval-Augmented Generation)

### Le problème que ça résout

**Sans RAG**, si je demande à un LLM (Claude) :
> *"Est-ce que MFA TOTP est suffisant pour PCI-DSS ?"*

→ Claude répond avec sa connaissance générale. **Pas auditable**, peut halluciner, pas spécifique au contexte de Coface.

**Avec RAG** :
1. Je cherche dans une **knowledge base** les passages pertinents
2. J'**injecte** ces passages dans le prompt comme contexte
3. Je demande à Claude de raisonner en s'appuyant **sur ces sources**

→ Claude peut citer la source. **Chaque décision est traçable.** DORA Article 28 happy. ✓

### Les 2 phases du RAG

```
PHASE 1 — INGESTION (offline, faite 1 fois)
─────────────────────────────────────────
.md → chunking → embeddings → vector store

PHASE 2 — QUERY (à chaque question)
─────────────────────────────────────────
question → embedding → search → top-K chunks → LLM
```

### L'analogie qui m'a tout fait comprendre

Imagine une **bibliothèque avec 28 livres**. Chaque livre a une **étiquette de couleur** qui résume son sujet. Quand tu poses une question, ta question reçoit aussi une étiquette de couleur. Le bibliothécaire (ChromaDB) regarde les 28 livres et te tend les **2 dont la couleur ressemble le plus à la tienne**.

La "couleur" = le vecteur d'embedding. La "ressemblance de couleur" = la similarité cosinus.

### RAG vs Fine-tuning (à savoir)

| Critère | RAG | Fine-tuning |
|---|---|---|
| Coût initial | Faible (embeddings + DB) | Élevé (entraînement GPU) |
| Update | Immédiat (modifier la KB) | Réentraîner |
| Traçabilité | Forte (citations) | Faible (poids opaques) |
| Connaissance générale | Non modifiée | Modifiée (risque catastrophic forgetting) |

**En 2026, on commence presque toujours par RAG**, et on fine-tune seulement si le RAG ne suffit pas.

---

<a id="5"></a>
## 5. Les embeddings — la magie expliquée

### Définition

Un **embedding** est une fonction qui transforme un texte en une **liste de N nombres** (par exemple 384 chiffres). Cette liste est appelée **vecteur**. Les textes qui ont des sens **proches** produisent des vecteurs **proches**.

```
"politique MFA"                  → [0.23, -0.81, 0.05, ...] (384 chiffres)
"authentification multi-facteur" → [0.21, -0.79, 0.07, ...] (384 chiffres)
                                     ↑ très proches → sens proche !

"stratégie de backup"            → [-0.45, 0.12, 0.88, ...]
                                     ↑ très différent → sens éloigné
```

### Mais comment ça marche ?

Le modèle (`sentence-transformers`) est un **réseau de neurones** entraîné sur des **milliards de paires de phrases**. Le but de l'entraînement : faire en sorte que les phrases du même sujet aient des vecteurs proches.

### L'intuition géométrique

Imagine un **espace en 384 dimensions** (impossible à visualiser, mais c'est juste une généralisation de la 2D/3D). Chaque texte est un **point** dans cet espace. Les textes du même sujet **se regroupent**.

En 2D simplifié :

```
              IAM
              │
        •MFA   • PAM
        • IAM  • RBAC
              │
              │       Crypto
──────────────┼────────────────► Espace conceptuel
              │       • AES
              │       • TLS
              │       • HSM
              │
            Backup
              • RTO
              • RPO
```

### Modèles d'embedding disponibles

| Modèle | Taille | Multilingue ? | Niveau |
|---|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2` | 120 MB | Oui | Mon choix actuel — généraliste basique |
| `intfloat/multilingual-e5-large` | 560 MB | Oui | Solide compromis |
| `BAAI/bge-m3` | 2 GB | Oui | Leader open-source 2024-2025 |
| `text-embedding-3-small` (OpenAI) | API | Oui | Production-grade, payant |
| `voyage-3` (Voyage AI) | API | Oui | Recommandé par Anthropic |

**Mon choix** : `paraphrase-multilingual-MiniLM-L12-v2` parce que local, gratuit, multilingue. **Limite observée** : peu performant sur le jargon technique cyber (cf. chapitre 9).

---

<a id="6"></a>
## 6. ChromaDB : la base vectorielle

### Pourquoi pas une base SQL classique ?

Une base SQL ne sait pas répondre à *"trouve-moi le texte le plus proche sémantiquement de X"*. Elle sait répondre à *"trouve-moi les textes où le mot Y apparaît"*. Pour la recherche sémantique, il faut **stocker et comparer des vecteurs efficacement** → vector database.

### ChromaDB en pratique

```python
import chromadb

# Création d'un client persistant (stockage sur disque)
client = chromadb.PersistentClient(path="./.chroma_db")

# Création d'une "collection" (équivalent d'une table SQL)
collection = client.get_or_create_collection(
    name="ma_collection",
    embedding_function=my_embedder,
    metadata={"hnsw:space": "cosine"}    # métrique de similarité
)

# Ajouter des documents
collection.upsert(
    ids=["doc1", "doc2"],
    documents=["texte 1", "texte 2"],
    metadatas=[{"source": "nist"}, {"source": "dora"}]
)

# Rechercher
results = collection.query(
    query_texts=["ma question"],
    n_results=2,
    where={"source": "nist"}    # filtre optionnel sur les metadata
)
```

### Concept important : `upsert` vs `insert`

- `insert` : crée un nouveau doc. Si l'ID existe déjà → erreur.
- `upsert` : crée s'il n'existe pas, met à jour s'il existe. **Idempotent.**

L'idempotence permet de **relancer le même script 100 fois sans accumuler de doublons**.

### Les métadonnées

Chaque chunk peut être tagué avec des métadonnées arbitraires (`source`, `domain`, `date`, etc.). C'est **crucial** pour 2 raisons :

1. **Filtrage des recherches** (`where={"source": "nist"}`)
2. **Traçabilité** : on sait d'où vient chaque chunk → audit DORA

### HNSW (Hierarchical Navigable Small World)

Quand tu fais une `query`, ChromaDB doit comparer ton vecteur à TOUS les vecteurs stockés. Sur 28 chunks : facile. Sur 1 million de chunks : 1 million de comparaisons à chaque query → trop lent.

**HNSW** est un **index** qui organise les vecteurs en graphe multi-niveaux. La recherche devient **logarithmique** au lieu de linéaire (`O(log N)` au lieu de `O(N)`).

**À retenir** : HNSW = la magie qui rend les vector DBs scalables. C'est ce que dit "ChromaDB scale à des millions de vecteurs".

---

<a id="7"></a>
## 7. Similarité cosinus & retrieval

### Le principe

La **similarité cosinus** mesure l'**angle** entre deux vecteurs (pas leur distance).

```
2 vecteurs IDENTIQUES        → cos(0°) = 1.0      Similarité MAX
2 vecteurs PERPENDICULAIRES  → cos(90°) = 0.0     Aucun rapport
2 vecteurs OPPOSÉS           → cos(180°) = -1.0   Contraires
```

### Pourquoi cosinus et pas distance euclidienne ?

Parce que **la longueur (norme) des vecteurs d'embedding ne porte pas d'information sémantique**. Seule la **direction** compte. Deux textes peuvent avoir des vecteurs de longueurs différentes mais parler du même sujet → la cosinus dit "même direction" même si distance ≠ 0.

### Échelle pratique des scores

| Score | Interprétation |
|---|---|
| `> 0.8` | Quasi-identique |
| `0.7 - 0.8` | Très pertinent |
| `0.5 - 0.7` | Pertinent |
| `0.3 - 0.5` | Douteux — peut-être lié, peut-être pas |
| `< 0.3` | Non pertinent |

### Mes scores observés au test J1

| Question | Top 1 sim | Verdict |
|---|---|---|
| IAM (MFA admin) | 0.579 | Pertinent ✓ |
| Crypto (chiffrement repos) | **0.454** | Douteux ⚠ |
| IR (plan IR) | 0.632 | Pertinent ✓ |

**Le modèle me disait LUI-MÊME** "je suis pas sûr" sur la crypto (score bas). C'est important de lire les scores, pas juste accepter le top-1.

---

<a id="8"></a>
## 8. Le chunking

### Pourquoi découper les documents ?

Si j'indexe un document entier (50 pages) comme un seul "chunk", deux problèmes :
1. **Précision de retrieval** : je veux trouver UNE section pertinente, pas tout le doc
2. **Fenêtre de contexte LLM** : on injectera ces chunks dans le prompt, ils doivent être courts

### Stratégies de chunking (à connaître pour l'entretien)

| Stratégie | Comment | Avantage | Inconvénient |
|---|---|---|---|
| **Fixed-size** | Découpe tous les N tokens | Universel | Peut couper au milieu d'une phrase |
| **Sliding window** | Chunks chevauchants | Meilleur recall | Plus de stockage |
| **Semantic** | Découpe basée sur changements de sujet | Précis | Coûteux à calculer |
| **Structural** (mon choix) | Découpe sur la structure (titres ##) | Préserve les unités sémantiques | Suppose une structure |

### Mon implémentation (par sections Markdown)

```python
def chunk_markdown(content: str) -> list[tuple[str, str]]:
    pattern = re.compile(r"^##\s+(.+)$", re.MULTILINE)
    matches = list(pattern.finditer(content))
    
    chunks = []
    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        body = content[start:end].strip()
        if body:
            chunks.append((title, body))
    return chunks
```

Pour NIST et DORA c'est parfait : chaque section `## XX-Y` représente **un contrôle complet et autonome**.

### Bonne pratique : inclure le titre dans le chunk indexé

Au moment d'embedder, je concatène `"## {title}\n\n{body}"`. Le titre est souvent le **mot-clé le plus discriminant**, donc l'inclure dans le texte indexé **booste le score de retrieval**.

---

<a id="9"></a>
## 9. Les limites observées (le cas crypto)

### Ce qui s'est passé

Question : *"Chiffrement des données au repos - Quel est votre standard ?"*

Résultat attendu : NIST SC-12 ou SC-13 (cryptographic protection).

Résultat obtenu : **NIST AU-11 (audit retention) avec score 0.454**.

### Pourquoi ça a échoué — diagnostic

Hypothèses, par ordre de probabilité :

1. **Modèle généraliste** : `paraphrase-multilingual-MiniLM-L12-v2` n'est pas entraîné spécifiquement sur du contenu cyber. Il comprend mal le jargon (AES, FIPS, HSM).

2. **Vocabulaire de la question peu spécifique** : "chiffrement" "standard" "données" sont des mots assez génériques en français.

3. **Le modèle multilingue dilue** : un modèle multilingue performe en général moins bien qu'un modèle monolingue spécialisé, sur des contenus très techniques.

### Mitigations possibles (à proposer en entretien)

| Mitigation | Effort | ROI attendu |
|---|---|---|
| **Metadata filtering** (filtrer par domaine) | Faible | Énorme — résout 80% des faux positifs |
| **Modèle d'embedding plus puissant** (BGE-M3) | Faible (1 ligne) | Significatif |
| **Hybrid retrieval** (BM25 + sémantique) | Moyen | Significatif |
| **Modèle cyber spécialisé** (SecureBERT) | Élevé | Variable — modèles peu matures |
| **Fine-tuning sur corpus cyber** | Très élevé | Maximum, mais peu réaliste à mon niveau |

**Mon choix pédagogique** : ne pas patcher la limite, garder le résultat tel quel et **savoir l'expliquer**. C'est plus impressionnant en entretien que de cacher le problème.

---

<a id="10"></a>
## 10. Le monde cyber autour du lab

### Les 4 référentiels à maîtriser pour l'entretien

| Référentiel | Type | Rôle |
|---|---|---|
| **DORA** (UE 2022/2554) | Réglementation UE | Impose la résilience opérationnelle aux entités financières (en vigueur 17 jan 2025) |
| **NIST AI RMF** | Framework de gouvernance IA | 4 fonctions : Govern, Map, Measure, Manage |
| **MITRE ATLAS** | Référentiel d'attaques | Liste des TTPs adverses ciblant l'IA. Équivalent ATT&CK pour l'IA. v5.1.0 avec 84 techniques |
| **OWASP Top 10 Agentic 2026** | Référentiel de vulnérabilités | Top 10 vulns des agents IA (ASI01 à ASI10) |

### Articles DORA importants pour le TPRM

- **Art. 28** : principes généraux gestion risque tiers TIC
- **Art. 28(3)** : évaluation préalable obligatoire avant contractualisation
- **Art. 29** : risque de concentration
- **Art. 30** : dispositions contractuelles essentielles

### Techniques MITRE ATLAS à connaître

- **AML.T0051** : LLM Prompt Injection
  - .000 : Direct (l'utilisateur tape le payload)
  - .001 : Indirect (le payload arrive via un doc ingéré → C'EST LE MIEN pour J3)
- **AML.T0085.001** : AI Agent Tools (abus des outils d'un agent)
- **AML.T0024** : Exfiltration via AI Inference API

### Risques OWASP Top 10 Agentic à retenir

- **ASI01 — Agent Goal Hijack** : détournement de l'objectif de l'agent
- **ASI02 — Tool Misuse** : abus des outils accessibles à l'agent
- **ASI04 — Supply Chain** : compromission des données ingérées
- **ASI06 — Memory Poisoning** : empoisonnement de la KB / mémoire

### TPRM (Third-Party Risk Management)

Processus d'évaluation et de gestion des risques liés aux **prestataires externes**. Question typique :
> *"Avant de signer avec ce fournisseur cloud, est-ce qu'il a un niveau de sécurité acceptable pour nos données ?"*

Standards de questionnaires utilisés :
- **CAIQ** (Cloud Security Alliance) — le mien
- **SIG** (Shared Assessments)
- **NIST 800-161** (supply chain)

---

<a id="glossaire"></a>
## 📖 Glossaire

| Terme | Définition |
|---|---|
| **2LoD** | Second Line of Defense — équipe qui surveille les contrôles opérationnels (1LoD) |
| **Agent (IA)** | LLM + outils + boucle de décision autonome |
| **CAIQ** | Consensus Assessments Initiative Questionnaire (CSA, public) |
| **Chunk** | Petit morceau autonome d'un document, unité d'indexation RAG |
| **Cosine similarity** | Mesure de l'angle entre 2 vecteurs (1=identique, 0=perpendiculaire) |
| **Dataclass** | Classe Python à boilerplate généré automatiquement |
| **Embedding** | Vecteur représentant le sens d'un texte |
| **Fail-fast** | Plante tôt avec un message clair plutôt que tard avec une erreur cryptique |
| **HNSW** | Index pour recherche approximative des plus proches voisins (vector DB) |
| **Idempotent** | Opération qu'on peut répéter sans changer le résultat |
| **Indirect Prompt Injection** | Payload caché dans un doc ingéré qui détourne le LLM |
| **LLM** | Large Language Model (Claude, GPT-4, etc.) — fait du raisonnement |
| **PAM** | Privileged Access Management (gestion des comptes à privilèges) |
| **RAG** | Retrieval-Augmented Generation — LLM + recherche dans une KB |
| **Sentence-transformers** | Lib Python pour embeddings de phrases |
| **Top-K retrieval** | Retourner les K résultats les plus proches |
| **TPRM** | Third-Party Risk Management |
| **Upsert** | Insert si nouveau, Update si existant (idempotent) |
| **Vector store** | Base de données qui stocke et compare des vecteurs |

---

<a id="révision"></a>
## ❓ Questions de révision (pour avant l'entretien)

Coche celles auxquelles tu peux répondre avec confiance.

### Niveau facile
- [ ] Qu'est-ce qu'un environnement virtuel Python ?
- [ ] Pourquoi utiliser `pathlib.Path` plutôt que `os.path` ?
- [ ] Quelle est la différence entre `@property` et une méthode classique ?
- [ ] Que veut dire "fail-fast" ?

### Niveau moyen
- [ ] Explique le RAG en 2 phrases.
- [ ] Quelles sont les 2 phases du RAG ?
- [ ] Qu'est-ce qu'un embedding ? Quelle est la dimension typique ?
- [ ] Que mesure la similarité cosinus ?
- [ ] Quel score de similarité considère-t-on comme "pertinent" ?
- [ ] Pourquoi utilise-t-on un vector store et pas une DB SQL ?

### Niveau avancé
- [ ] Quelle est la différence entre RAG et fine-tuning ?
- [ ] Pourquoi ChromaDB scale à des millions de vecteurs ?
- [ ] Quelles sont les 4 stratégies de chunking ?
- [ ] Pourquoi inclure le titre dans le chunk indexé ?
- [ ] Quelle est la limite principale d'un embedding model multilingue généraliste ?
- [ ] Quelles sont les 3 mitigations possibles pour améliorer le retrieval cyber ?

### Niveau "wow" pour le CISO
- [ ] Explique le lien entre DORA Art. 28 et la traçabilité d'un RAG.
- [ ] Quelle est la différence entre `AML.T0051.000` et `AML.T0051.001` ?
- [ ] Pourquoi l'approche `BUILD → ATTACK → DEFEND` démontre la posture 2LoD ?
- [ ] Pourquoi "Least-Agency" (OWASP) est important pour un agent qui évalue des fournisseurs ?

Si tu coches **les 4 niveaux**, tu es prêt pour Nicolas Andreu.

---

## 🚀 Ce qui vient en J2

- **Intégration Claude API** : on connecte le LLM qui va raisonner sur les chunks
- **Prompt engineering défensif** : balisage XML strict entre instructions et données (mitigation pré-attaque)
- **Output structuré JSON** : score, justification, sources citées
- **Boucle d'évaluation** sur les 15 questions du questionnaire AcmeCloud

**Concepts nouveaux à apprendre demain** :
- API Anthropic Claude (auth, request, response)
- Prompt engineering (system prompt, structure, balisage)
- Output structuré (JSON mode, function calling)
- Logging et observabilité d'un agent

---

## 🧠 Méta-leçon du jour

**Ce qui m'a le plus appris**, ce n'est pas le code qui marche. C'est le code qui **plante** (ModuleNotFoundError) et le RAG qui **rate** (crypto). Chaque obstacle a été l'occasion de comprendre **pourquoi** ça plante / rate.

**Règle pour la suite** : ne jamais "patcher" un bug sans comprendre la cause. Le patch sans compréhension produit du code fragile. Le bug compris produit du savoir transférable.

---

> _Notes prises par Yasser Moussaoui, 15 mai 2026. À relire au moins 2 fois avant l'entretien du 26 mai._