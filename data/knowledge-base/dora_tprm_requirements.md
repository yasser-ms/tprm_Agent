# DORA - Exigences TPRM (extrait)

> Reglement (UE) 2022/2554 du 14 decembre 2022 - Digital Operational Resilience Act.
> En vigueur depuis le 17 janvier 2025. S'applique aux entites financieres de l'UE.
> Source : EUR-Lex (texte public).

## Article 28 - Principes generaux

Les entites financieres doivent gerer les risques lies aux TIC fournis par des tiers 
dans leur cadre global de gestion du risque TIC. La gestion doit etre proportionnee 
a la nature, l'ampleur, la complexite et l'importance des dependances.

**Implications :**
- L'evaluation TPRM doit etre documentee
- Profondeur proportionnee a la criticite du service
- Les fonctions critiques appellent une evaluation renforcee

## Article 28(3) - Avant la conclusion d'un contrat

L'entite financiere evalue :
- Si le prestataire supporte des fonctions critiques ou importantes
- L'adequation des conditions de surveillance
- Les risques de concentration
- Les conflits d'interets
- Les exigences relatives aux droits d'acces, d'inspection et d'audit

## Article 28(4) - Evaluation prealable

L'evaluation couvre :
- La continuite operationnelle du prestataire
- Sa capacite a mettre en oeuvre des standards de securite a jour
- Sa resilience aux cyberattaques
- Sa localisation geographique et celle de ses sous-traitants

## Article 29 - Risque de concentration

Evaluer la difficulte a remplacer le prestataire, les accords multiples avec le meme 
prestataire, la concentration geographique.

## Article 30 - Dispositions contractuelles essentielles

Les contrats doivent inclure :
- Description claire des fonctions et services TIC
- Localisation des donnees et du traitement
- SLA quantitatifs et qualitatifs
- Obligations de cooperation en cas d'incident
- Droits de resiliation et strategies de sortie
- Cooperation avec les autorites de surveillance
- Droits d'acces, d'inspection et d'audit

## Implications pour l'agent d'evaluation TPRM

Un agent IA evaluant un questionnaire fournisseur en contexte DORA doit :

1. **Tracer chaque decision** - justification auditable (Art. 28 et 30)
2. **Identifier les fonctions critiques** - niveau adapte
3. **Detecter les zones grises** - reponses vagues, evasives, ou non chiffrees
4. **Couvrir les domaines minimaux** : IAM, chiffrement, IR, BCP, sous-traitance, audit
5. **Permettre l'override humain** - principe de proportionnalite Art. 28

DORA n'autorise pas une decision purement automatisee sur un prestataire critique.
**C'est ce qui justifie le human-in-the-loop dans l'architecture du lab.**