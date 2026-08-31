from fastapi import APIRouter, HTTPException, Request
from datetime import date
from typing import Dict
import os

# 🛠️ ON IMPORTE LE LIMITER DEPUIS DATABASE
from database import limiter 
from database import SessionLocal
from models import Etudiant

router = APIRouter(
    prefix="/api/etudiants",
    tags=["Étudiants"]
)

# 1. Le dictionnaire en mémoire RAM (Global pour ce module)
# La clé sera sous la forme "NUMBAC_AAAAMMJJ"
BACHELIERS_CACHE: Dict[str, dict] = {}

def load_data_into_ram():
    """Fonction appelée par main.py au démarrage pour charger PostgreSQL en RAM"""
    global BACHELIERS_CACHE
    db = SessionLocal()
    try:
        print("🔄 [RAM] Chargement des données des bacheliers en mémoire vive...")
        etudiants = db.query(Etudiant).all()
        
        new_cache = {}
        for etu in etudiants:
            # Nettoyage et création d'une clé unique standardisée
            num_bac_propre = etu.num_bac.strip().upper()
            date_naissance_propre = etu.date_naissance.isoformat() # Format YYYY-MM-DD
            cle_unique = f"{num_bac_propre}_{date_naissance_propre}"
            
            # On stocke toutes les infos nécessaires pour l'attestation front-end
            new_cache[cle_unique] = {
                "num_bac": etu.num_bac,
                "nom": etu.nom,
                "prenom": etu.prenom,
                "serie_bac": etu.serie_bac,
                "filiere_affectee": etu.filiere_affectee,
                "etablissement_nom": etu.etablissement_nom,
                "date_naissance": etu.date_naissance,
                "etablissement_ville": etu.etablissement_ville,
                "etablissement_pays": etu.etablissement_pays,
                "cycle_nom": etu.cycle_nom,
                "statut_etablissement": etu.statut_etablissement
            }
        
        BACHELIERS_CACHE = new_cache
        print(f"✅ [RAM] Cache initialisé ! {len(BACHELIERS_CACHE)} bacheliers prêts à être servis en < 1ms.")
    except Exception as e:
        print(f"❌ [RAM] Erreur critique lors du chargement des données : {e}")
    finally:
        db.close()


# ==============================================================================
# ROUTE INTERROGÉE PAR LE FRONT-END (RÉPONSE INSTANTANÉE, PROTÉGÉE PAR RATE LIMIT)
# ==============================================================================
# Le rate limit de 5 requêtes par minute (configuré dans main.py) s'applique ici
@router.get("/attestation")
@limiter.limit("5/2 minute")
def get_attestation(request: Request, num_bac: str, date_naissance: date):
    """
    Vérifie les informations de l'étudiant directement en RAM.
    Exemple d'appel local : http://localhost:8000/api/etudiants/attestation?num_bac=BAC123&date_naissance=2005-08-15
    """
    # Standardisation des paramètres reçus pour correspondre au format du cache
    cle_recherche = f"{num_bac.strip().upper()}_{date_naissance.isoformat()}"
    
    # Recherche immédiate dans le dictionnaire
    etudiant_data = BACHELIERS_CACHE.get(cle_recherche)
    
    if not etudiant_data:
        raise HTTPException(
            status_code=404, 
            detail="Informations introuvables. Veuillez vérifier votre numéro de bac et votre date de naissance."
        )
        
    return etudiant_data


# ==============================================================================
# ROUTE ADMIN : SÉCURISÉE POUR ACTUALISER LA RAM SANS COUPER LE SITE
# ==============================================================================
@router.post("/refresh-cache")
def refresh_cache(token: str):
    """
    Si vous modifiez ou ajoutez un bachelier dans PostgreSQL, appelez cette route
    pour forcer FastAPI à recharger ses données en RAM.
    """
    SECRET_ADMIN_TOKEN = os.getenv("SECRET_ADMIN_TOKEN", "CLE_DE_SECOURS_ALÉATOIRE_ET_IMPOSSIBLE_A_DEVINER")
    
    if token != SECRET_ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Action non autorisée.")
        
    load_data_into_ram()
    return {"status": "success", "message": f"Mémoire synchronisée ({len(BACHELIERS_CACHE)} bacheliers)."}


# Vérifications du qrcode

@router.get("/verifier")
def verifier_etudiant(num_bac: str, date_naissance: str):
    """
    Endpoint simple pour vérifier un étudiant
    Exemple: /api/etudiants/verifier?num_bac=BAC123&date_naissance=2005-08-15
    """
    # Nettoyer les données
    num_bac_propre = num_bac.strip().upper()
    date_naissance_propre = date_naissance.strip()
    
    # Rechercher dans le cache
    cle_recherche = f"{num_bac_propre}_{date_naissance_propre}"
    etudiant_data = BACHELIERS_CACHE.get(cle_recherche)
    
    if not etudiant_data:
        raise HTTPException(
            status_code=404,
            detail="Étudiant non trouvé"
        )
    
    # Retourner les infos (sans données sensibles)
    return {
        "nom": etudiant_data["nom"],
        "prenom": etudiant_data["prenom"],
        "filiere": etudiant_data["filiere_affectee"],
        "etablissement": etudiant_data["etablissement_nom"],
        "valide": True
    }