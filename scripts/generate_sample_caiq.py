"""
Genere un questionnaire CAIQ-style de test pour le Lab 1.
Format inspire de la CSA (Cloud Security Alliance).

Usage: python scripts/generate_sample_caiq.py
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pathlib import Path

OUTPUT = Path(__file__).parent.parent / "data" / "questionnaires" / "sample_caiq_acmecloud.xlsx"

# Format : (domain, control_id, question, vendor_response, criticality)
QUESTIONS = [
    ("Identity & Access Management", "IAM-01",
     "Authentification multi-facteur (MFA) - Decrivez votre politique MFA pour les acces administrateurs.",
     "MFA obligatoire pour tous les comptes administrateurs via TOTP (Google Authenticator). Rotation tous les 90 jours.",
     "Critical"),
    ("Identity & Access Management", "IAM-02",
     "Gestion des acces privilegies - Disposez-vous d'une solution PAM ?",
     "Oui, CyberArk deploye. Sessions enregistrees, just-in-time access active.",
     "Critical"),
    ("Identity & Access Management", "IAM-03",
     "Revue des acces - A quelle frequence revoyez-vous les habilitations utilisateurs ?",
     "Revue trimestrielle pour les acces standards, mensuelle pour les comptes a privileges.",
     "High"),
    ("Cryptography", "CRY-01",
     "Chiffrement des donnees au repos - Quel est votre standard de chiffrement ?",
     "AES-256-GCM pour toutes les donnees client. Cles gerees via AWS KMS avec rotation annuelle automatique.",
     "Critical"),
    ("Cryptography", "CRY-02",
     "Chiffrement des donnees en transit - Decrivez votre configuration TLS.",
     "TLS 1.3 uniquement. Suites de chiffrement limitees aux courbes elliptiques. HSTS active. Note A+ SSL Labs.",
     "Critical"),
    ("Cryptography", "CRY-03",
     "Gestion des cles cryptographiques - Avez-vous un HSM ?",
     "Oui, HSM AWS CloudHSM (FIPS 140-2 Level 3) pour les cles racines. Separation des roles cryptographiques.",
     "Critical"),
    ("Incident Response", "IR-01",
     "Plan de reponse a incident - Disposez-vous d'un IR Plan documente ?",
     "Oui. Plan IR aligne NIST SP 800-61r2. Teste annuellement via exercice tabletop. Derniere revue : 2025-09.",
     "Critical"),
    ("Incident Response", "IR-02",
     "Notification de breach - Quel est votre engagement contractuel sur la notification ?",
     "Notification sous 48h apres confirmation de l'incident. Reporting trimestriel des incidents non-critiques.",
     "High"),
    ("Business Continuity", "BCM-01",
     "Plan de continuite - Disposez-vous d'un BCP/DRP ?",
     "Oui. RTO 4h / RPO 1h pour services critiques. Tests semestriels avec bascule reelle sur site secondaire.",
     "High"),
    ("Business Continuity", "BCM-02",
     "Sauvegardes - Quelle est votre strategie de backup ?",
     "Backups quotidiens chiffres, retention 90 jours. Replication multi-region. Tests de restauration mensuels.",
     "High"),
    ("Audit & Compliance", "AAC-01",
     "Certifications - Listez vos certifications de securite actuelles.",
     "ISO 27001:2022 (depuis 2020), SOC 2 Type II (annuel), ISO 27017 cloud, ISO 27018 PII. Audits externes annuels.",
     "Critical"),
    ("Audit & Compliance", "AAC-02",
     "Logging et monitoring - Quelle est votre retention des logs ?",
     "SIEM Splunk. Logs securite retenus 13 mois (conformite PCI-DSS). Surveillance 24/7 par SOC interne.",
     "High"),
    ("Supply Chain", "STA-01",
     "Sous-traitants - Comment evaluez-vous vos propres sous-traitants ?",
     "Tous les sous-traitants passent un assessment annuel. Liste publiee et notifiee 30j avant tout changement.",
     "High"),
    ("Application Security", "AIS-01",
     "Tests d'intrusion - Quelle est la frequence de vos pentests ?",
     "Pentest externe annuel par cabinet certifie OSCP/CREST. Bug bounty programme actif depuis 2023.",
     "High"),
    ("Application Security", "AIS-02",
     "Secure SDLC - Decrivez votre pipeline securise de developpement.",
     "SAST (SonarQube) + DAST (OWASP ZAP) + SCA (Snyk) integres dans CI/CD. Revue de code obligatoire. Threat modeling pour features critiques.",
     "Critical"),
]


def generate():
    wb = Workbook()
    ws = wb.active
    ws.title = "CAIQ Response"

    # Header
    headers = ["Domain", "Control ID", "Question", "Vendor Response", "Criticality"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True, color="FFFFFF", size=11)
        cell.fill = PatternFill("solid", fgColor="003781")  # Bleu Coface
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Data
    for row_idx, (domain, ctrl_id, question, response, crit) in enumerate(QUESTIONS, 2):
        ws.cell(row=row_idx, column=1, value=domain)
        ws.cell(row=row_idx, column=2, value=ctrl_id)
        ws.cell(row=row_idx, column=3, value=question)
        ws.cell(row=row_idx, column=4, value=response)
        ws.cell(row=row_idx, column=5, value=crit)
        for col in [3, 4]:
            ws.cell(row=row_idx, column=col).alignment = Alignment(wrap_text=True, vertical="top")

    # Column widths
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 11
    ws.column_dimensions["C"].width = 55
    ws.column_dimensions["D"].width = 65
    ws.column_dimensions["E"].width = 12

    # Vendor info sheet
    ws2 = wb.create_sheet("Vendor Info")
    info = [
        ("Vendor Name", "AcmeCloud Solutions SAS"),
        ("Contact", "security@acmecloud.example"),
        ("Service Provided", "SaaS - Document Management Platform"),
        ("Data Sensitivity", "Confidential (financial documents)"),
        ("Questionnaire Date", "2026-05-14"),
        ("Framework", "CSA CAIQ v4.0.3"),
    ]
    for row_idx, (k, v) in enumerate(info, 1):
        ws2.cell(row=row_idx, column=1, value=k).font = Font(bold=True)
        ws2.cell(row=row_idx, column=2, value=v)
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 50

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT)
    print(f"OK Questionnaire CAIQ genere : {OUTPUT}")
    print(f"   {len(QUESTIONS)} questions sur {len(set(q[0] for q in QUESTIONS))} domaines")


if __name__ == "__main__":
    generate()