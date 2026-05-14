# Criteres d'Evaluation TPRM par Domaine

## Identity & Access Management (IAM)

**Reponse SATISFAISANTE :**
- MFA active pour TOUS les administrateurs
- Solution PAM (CyberArk, BeyondTrust, etc.) deployee
- Just-in-Time (JIT) access pour les comptes a privileges
- Revue des acces trimestrielle minimum (mensuelle pour comptes privilegies)
- Journalisation et enregistrement des sessions administrateurs
- Procedure documentee de provisioning/deprovisioning

**Signaux d'ALERTE :**
- Pas de MFA, ou MFA optionnelle, ou MFA uniquement sur comptes privilegies
- MFA par SMS uniquement (vulnerable au SIM swapping)
- Comptes partages "admin" ou "root"
- Revues d'acces annuelles ou inexistantes
- Reponses vagues ("nous suivons les bonnes pratiques")

## Cryptography (CRY)

**Reponse SATISFAISANTE :**
- Chiffrement au repos : AES-256 (GCM ou CBC avec HMAC)
- Chiffrement en transit : TLS 1.2 minimum, TLS 1.3 recommande
- Gestion des cles via KMS ou HSM FIPS 140-2 Level 2+ (Level 3 pour cles racines)
- Rotation des cles automatisee
- Note A ou A+ sur SSL Labs / Qualys

**Signaux d'ALERTE :**
- Algorithmes faibles : DES, 3DES, MD5, SHA-1, RC4
- TLS 1.0 ou 1.1 encore acceptes
- Cles en clair dans des fichiers de config
- Pas de HSM mentionne pour les cles sensibles
- "Nous utilisons le chiffrement standard" sans precision

## Incident Response (IR)

**Reponse SATISFAISANTE :**
- Plan IR aligne sur un referentiel (NIST 800-61, ISO 27035)
- Equipe IR identifiee avec roles definis
- Tests tabletop au moins annuels
- Notification de breach contractualisee, SLA clair (24-72h max)
- Capacite forensics (interne ou prestataire identifie)

**Signaux d'ALERTE :**
- "Nous avons un plan" sans precision sur les tests
- SLA de notification > 72h ou non specifie
- Pas d'equipe dediee ni de contact 24/7
- Pas de coordination avec autorites mentionnee

## Business Continuity (BCM)

**Reponse SATISFAISANTE :**
- BCP et DRP distincts mais coordonnes
- RTO/RPO chiffres et adaptes a la criticite
- Backups 3-2-1 chiffres
- Tests de restauration mensuels minimum
- Bascule reelle testee annuellement

**Signaux d'ALERTE :**
- "Nous faisons des backups" sans precision
- Tests de restauration inexistants
- RTO/RPO non chiffres
- Pas de site de secours geographiquement distant

## Audit & Compliance (AAC)

**Reponse SATISFAISANTE :**
- Certifications actives et recentes (ISO 27001, SOC 2 Type II)
- Audits externes annuels
- SIEM deploye avec couverture complete
- Retention logs adaptee aux obligations (PCI-DSS 1 an, RGPD selon finalite)
- SOC interne ou outsource 24/7

**Signaux d'ALERTE :**
- Certifications expirees ou perimetre limite
- "En cours de certification" depuis longtemps
- Pas de SIEM ou couverture partielle
- Retention des logs < 12 mois

## Supply Chain (STA)

**Reponse SATISFAISANTE :**
- Inventaire complet des sous-traitants
- Evaluation initiale et continue (annuelle minimum)
- Clauses contractuelles de securite avec audit rights
- Notification proactive des changements (prevoyance 30-90j)

**Signaux d'ALERTE :**
- Liste des sous-traitants non communiquee
- Pas d'evaluation periodique
- Pas de droit d'audit
- Notification retroactive

## Application Security (AIS)

**Reponse SATISFAISANTE :**
- Pentest annuel externe minimum, cabinet certifie (OSCP, CREST, PASSI)
- SAST + DAST + SCA dans le pipeline CI/CD
- Revue de code obligatoire avec regles documentees
- Threat modeling sur features critiques
- Formation securite des developpeurs

**Signaux d'ALERTE :**
- Pas de pentest externe
- "Nous suivons OWASP" sans precision sur les outils
- Pas de SAST/DAST mentionnes
- Pas de revue de code, ou revue informelle