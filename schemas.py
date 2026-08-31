from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional

# ============================================
# 1. ÉTUDIANT
# ============================================

class EtudiantCreate(BaseModel):
    """Ajouter un étudiant (admin)"""
    num_bac: str
    date_naissance: date
    nom: str
    prenom: str
    serie_bac: str
    filiere_affectee: str
    etablissement_nom: str
    etablissement_ville: Optional[str] = None
    etablissement_pays: Optional[str] = None
    cycle_nom: str
    statut_etablissement: str


class EtudiantUpdate(BaseModel):
    """Modifier un étudiant (admin)"""
    num_bac: Optional[str] = None
    date_naissance: Optional[date] = None
    nom: Optional[str] = None
    prenom: Optional[str] = None
    serie_bac: Optional[str] = None
    filiere_affectee: Optional[str] = None
    etablissement_nom: Optional[str] = None
    etablissement_ville: Optional[str] = None
    etablissement_pays: Optional[str] = None
    cycle_nom: Optional[str] = None
    statut_etablissement: Optional[str] = None