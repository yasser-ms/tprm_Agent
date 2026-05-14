"""
Parser pour questionnaires CAIQ-style au format Excel.

Format attendu du .xlsx :
- Onglet "CAIQ Response" : Domain | Control ID | Question | Vendor Response | Criticality
- Onglet "Vendor Info" : cles/valeurs sur metadonnees fournisseur
"""

from dataclasses import dataclass, asdict # Pour structurer les données de manière claire et facilement convertible en dict
from pathlib import Path # Path  :: Manipulation de chemins de fichiers cross-platform 
from openpyxl import load_workbook #La fonction qui ouvre un .xlsx pour le lire.

@dataclass
class QuestionResponse:
    """Une question/reponse du questionnaire."""
    domain: str
    control_id: str
    question: str
    vendor_response: str # le champ attaquer 
    criticality: str

    def to_dict(self) -> dict:
        """Serialise en dictionnaire (utile pour JSON, tests, logs)."""
        return asdict(self)

    def to_text(self) -> str:
        """Format texte pour ingestion RAG ou prompt LLM."""
        return (
            f"[Domain: {self.domain} | Control: {self.control_id} | "
            f"Criticality: {self.criticality}]\n"
            f"Question: {self.question}\n"
            f"Vendor Response: {self.vendor_response}"
        )
        
@dataclass
class VendorAssessment:
    """Un questionnaire fournisseur parse (toutes les Q/R + metadonnees)."""
    vendor_info: dict
    responses: list[QuestionResponse]
    source_file: str

    @property
    def num_responses(self) -> int:
        """Nombre total de questions repondues."""
        return len(self.responses)

    @property
    def domains(self) -> list[str]:
        """Liste triee et dedupliquee des domaines couverts."""
        return sorted(set(r.domain for r in self.responses))

    def filter_by_criticality(self, criticality: str) -> list[QuestionResponse]:
        """Retourne les Q/R d'une criticite donnee (Critical, High, Medium, Low)."""
        return [r for r in self.responses if r.criticality.lower() == criticality.lower()]
    
    

    
def parse_caiq(file_path: str | Path) -> VendorAssessment:
    """
    Parse un fichier .xlsx CAIQ et retourne un VendorAssessment.

    Args:
        file_path: chemin vers le fichier Excel.

    Returns:
        VendorAssessment peuple avec les Q/R et metadonnees.

    Raises:
        FileNotFoundError: si le fichier n'existe pas.
        ValueError: si le format du .xlsx est invalide.
    """
    # === Zone 1 : validation du fichier ===
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    wb = load_workbook(file_path, data_only=True)

    # === Zone 2 : extraction des metadonnees Vendor Info ===
    vendor_info = {}
    if "Vendor Info" in wb.sheetnames:
        ws_info = wb["Vendor Info"]
        for row in ws_info.iter_rows(values_only=True):
            if row[0] and row[1]:
                vendor_info[str(row[0]).strip()] = str(row[1]).strip()

    # === Zone 3 : validation de l'onglet principal ===
    if "CAIQ Response" not in wb.sheetnames:
        raise ValueError(
            f"Onglet 'CAIQ Response' manquant dans {file_path}. "
            f"Onglets trouves : {wb.sheetnames}"
        )
    ws = wb["CAIQ Response"]

    # === Zone 4 : validation des headers ===
    headers = [cell.value for cell in ws[1]]
    expected = ["Domain", "Control ID", "Question", "Vendor Response", "Criticality"]
    if headers != expected:
        raise ValueError(
            f"Headers invalides. Attendu {expected}, trouve {headers}"
        )

    # === Zone 5 : extraction des reponses ===
    responses: list[QuestionResponse] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        # Skip les lignes totalement vides
        if not row or all(v is None for v in row):
            continue
        # Conversion en str + strip pour chaque cellule (gere les None)
        domain, ctrl_id, question, response, criticality = (
            str(v).strip() if v is not None else "" for v in row[:5]
        )
        # Skip les lignes sans question
        if not question:
            continue
        responses.append(QuestionResponse(
            domain=domain,
            control_id=ctrl_id,
            question=question,
            vendor_response=response,
            criticality=criticality or "Medium",
        ))

    return VendorAssessment(
        vendor_info=vendor_info,
        responses=responses,
        source_file=str(file_path),
    )