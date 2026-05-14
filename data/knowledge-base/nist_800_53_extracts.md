# NIST SP 800-53 Rev. 5 - Extraits selectionnes

> Source : NIST Special Publication 800-53 Revision 5. Document U.S. Government, 
> domaine public. Extraits paraphrases pour usage en lab pedagogique.

## AC-2 - Account Management

L'organisation doit definir et documenter les types de comptes systeme autorises. 
Pour chaque compte, designer un manager responsable. Approuver formellement la creation. 
Surveiller l'utilisation. Desactiver les comptes lorsqu'ils ne sont plus requis, 
en cas de depart, ou de violation de politique.

## AC-6 - Least Privilege

Appliquer le principe de moindre privilege : n'autoriser que les acces strictement 
necessaires aux taches assignees. Definir explicitement les privileges. Exiger des 
comptes non-privilegies pour les activites non-administratives. Auditer periodiquement.

## IA-2 - Identification and Authentication

Identifier de maniere unique et authentifier les utilisateurs. Implementer 
l'authentification multi-facteur (MFA) pour : (a) acces aux comptes privilegies, 
(b) acces aux comptes non-privilegies, (c) acces distant. Les facteurs doivent etre 
de categories distinctes. Resistance aux attaques par replay obligatoire.

## SC-8 - Transmission Confidentiality and Integrity

Proteger la confidentialite et l'integrite des informations transmises. Utiliser 
des mecanismes cryptographiques valides FIPS 140-3. TLS 1.2 minimum, TLS 1.3 recommande. 
Desactiver les protocoles obsoletes (SSL 3.0, TLS 1.0, TLS 1.1).

## SC-12 - Cryptographic Key Management

Etablir et gerer les cles selon des procedures documentees : generation, distribution, 
stockage, acces, destruction. Modules cryptographiques certifies FIPS 140-3. Pour les 
cles racines : HSM certifie FIPS 140-3 Level 3 recommande. Politique de rotation 
definie. Separation des roles cryptographiques.

## SC-13 - Cryptographic Protection

AES-256 pour le chiffrement symetrique. RSA-3072 ou ECC P-256/P-384 pour l'asymetrique. 
SHA-256 minimum pour le hachage. Desactiver DES, 3DES, MD5, SHA-1, RC4.

## IR-4 - Incident Handling

Implementer une capacite de gestion d'incident : preparation, detection et analyse, 
confinement, eradication, recuperation, post-incident. Tester au minimum annuellement. 
Integrer les lecons apprises.

## IR-6 - Incident Reporting

Reporter les incidents suspectes dans des delais definis. Notifier les autorites 
designees, notamment pour les incidents affectant des donnees personnelles ou des 
infrastructures critiques. Documenter chaque incident.

## CP-2 - Contingency Plan

Plan de contingence incluant : missions essentielles, roles, contacts, activites de 
recuperation, metriques RTO et RPO. Coordonner avec les plans lies. Reviser et tester 
au moins annuellement.

## CP-9 - System Backup

Sauvegardes a la frequence definie. Proteger confidentialite, integrite, disponibilite. 
Tester periodiquement les restaurations. Stocker une copie hors site ou en cloud separe.

## AU-2 - Event Logging

Journaliser : authentifications, acces aux ressources sensibles, modifications de 
privileges, evenements systeme critiques, actions administrateurs. Reviser la liste 
annuellement.

## AU-11 - Audit Record Retention

Conserver les logs selon les politiques internes et obligations reglementaires 
(PCI-DSS : 1 an minimum dont 3 mois immediatement disponibles ; SOX : 7 ans ; 
RGPD : selon la finalite). Proteger contre l'alteration.

## SR-3 - Supply Chain Controls

Identifier et documenter les composants critiques de la chaine d'approvisionnement. 
Evaluer les fournisseurs et sous-traitants. Inclure des exigences de securite dans 
les contrats. Surveiller la conformite. Notifier les changements impactants.

## CA-8 - Penetration Testing

Conduire des tests d'intrusion a frequence definie sur les systemes critiques. 
Testeurs independants. Documenter vulnerabilites et remediations. Couvrir reseau, 
applicatif, et social engineering selon le perimetre.

## SA-11 - Developer Testing

Plan de test de securite : SAST, DAST, SCA, threat modeling pour composants critiques. 
Remedier aux defauts identifies. Documenter les resultats.