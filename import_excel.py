import os
import sys
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Etudiant

# Récupération dynamique de l'URL de base de données
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:stephane%402001@localhost:5432/sosup_preprod"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def importer_bacheliers(chemin_excel: str):
    if not os.path.exists(chemin_excel):
        print(f"❌ Erreur : Le fichier '{chemin_excel}' est introuvable.")
        return

    print(f"📊 Lecture du fichier Excel : {chemin_excel}...")
    # On force le type 'str' sur le numéro de bac pour préserver le format exact
    df = pd.read_excel(chemin_excel, dtype={"num_bac": str})
    
    # Nettoyage des valeurs vides pour PostgreSQL
    df = df.where(pd.notnull(df), None)
    
    total_lignes = len(df)
    print(f"🔍 {total_lignes} bacheliers détectés dans le fichier Excel.")

    db = SessionLocal()
    try:
        print("🧹 Nettoyage de la table de production avant importation...")
        db.query(Etudiant).delete()
        db.commit()

        print("🌱 Début de l'injection massive vers PostgreSQL...")
        
        lot_etudiants = []
        compteur = 0

        for _, row in df.iterrows():
            # Conversion sécurisée de la date
            date_brute = pd.to_datetime(row['date_naissance'])
            
            etudiant = Etudiant(
                num_bac=str(row['num_bac']).strip().upper(),
                date_naissance=date_brute.date(),
                nom=str(row['nom']).strip().upper(),
                prenom=str(row['prenom']).strip(),
                serie_bac=str(row['serie_bac']).strip().upper(),
                filiere_affectee=str(row['filiere_affectee']).strip(),
                etablissement_nom=str(row['etablissement_nom']).strip(),
                etablissement_ville=row.get('etablissement_ville'),
                etablissement_pays=row.get('etablissement_pays'),
                cycle_nom=str(row['cycle_nom']).strip(),
                statut_etablissement=str(row['statut_etablissement']).strip()
            )
            lot_etudiants.append(etudiant)
            compteur += 1

            # Envoi par paquets de 1 000 pour optimiser la connexion réseau avec Neon
            if len(lot_etudiants) >= 1000:
                db.bulk_save_objects(lot_etudiants)
                db.commit()
                print(f"⏳ {compteur}/{total_lignes} bacheliers injectés...")
                lot_etudiants = []

        # Sauvegarde du dernier lot restant
        if lot_etudiants:
            db.bulk_save_objects(lot_etudiants)
            db.commit()

        print(f"✅ Importation réussie ! {compteur} bacheliers enregistrés avec succès dans PostgreSQL.")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur critique lors de l'importation : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("⚠️ Veuillez préciser le fichier Excel. Exemple : python import_excel.py liste.xlsx")
    else:
        importer_bacheliers(sys.argv[1])
