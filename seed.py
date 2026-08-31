from datetime import date
from database import SessionLocal
from models import Etudiant

def seed_db():
    db = SessionLocal()
    try:
        # 🔄 NETTOYAGE: Supprime les anciens enregistrements pour éviter les conflits
        print("🧹 Nettoyage de la table des étudiants...")
        db.query(Etudiant).delete()
        db.commit()

        print("🌱 Insertion de bacheliers de test...")
        
        # Création des 4 faux étudiants
        test_students = [
            Etudiant(
                num_bac="BAC2026001",
                date_naissance=date(2005, 5, 12),
                nom="KOFFI",
                prenom="Jean",
                email="jean.koffi@example.com",
                serie_bac="D",
                filiere_affectee="Génie Logiciel",
                etablissement_nom="Université Polytechnique",
                etablissement_ville="Abidjan",
                etablissement_pays="Côte d'Ivoire",
                cycle_nom="Licence",
                statut_etablissement="Public"
            ),
            Etudiant(
                num_bac="BAC2026002",
                date_naissance=date(2006, 8, 24),
                nom="DIALLO",
                prenom="Aïcha",
                email="aicha.diallo@example.com",
                serie_bac="C",
                filiere_affectee="Médecine",
                etablissement_nom="Faculté des Sciences de la Santé",
                etablissement_ville="Dakar",
                etablissement_pays="Sénégal",
                cycle_nom="Doctorat",
                statut_etablissement="Public"
            ),
            Etudiant(
                num_bac="BAC2026003",  # 💡 Modifié de BAC2026001 à BAC2026003 pour éviter un doublon de clé unique
                date_naissance=date(2005, 12, 30),
                nom="TRAORE",
                prenom="Moussa",
                email="moussa.traore@example.com",
                serie_bac="A",
                filiere_affectee="Droit Privé",
                etablissement_nom="Université Jean Lorougnon Guédé",
                etablissement_ville="Daloa",
                etablissement_pays="Côte d'Ivoire",
                cycle_nom="Licence",
                statut_etablissement="Public"
            ),
            Etudiant(
                num_bac="BAC2026042", 
                date_naissance=date(2006, 5, 14), 
                nom="KOFFI", 
                prenom="Amina", 
                email="amina.koffi@example.com", 
                serie_bac="D", 
                filiere_affectee="Sciences Biomédicales", 
                etablissement_nom="Université Nangui Abrogoua", 
                etablissement_ville="Abidjan", 
                etablissement_pays="Côte d'Ivoire", 
                cycle_nom="Licence", 
                statut_etablissement="Public" 
            )
        ]

        db.add_all(test_students)
        db.commit()
        print("✅ Données de test insérées avec succès dans PostgreSQL !")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l'insertion : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
