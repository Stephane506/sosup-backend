from sqlalchemy import Column, Integer, String, Date
from database import Base


class Etudiant(Base):
    __tablename__ = "etudiants"
    
    id_etudiant = Column(Integer, primary_key=True, index=True)
    num_bac = Column(String(20), unique=True, nullable=False, index=True)
    date_naissance = Column(Date, nullable=False)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    serie_bac = Column(String(10), nullable=False)
    filiere_affectee = Column(String(255), nullable=False)
    etablissement_nom = Column(String(255), nullable=False)
    etablissement_ville = Column(String(100))
    etablissement_pays = Column(String(100))
    cycle_nom = Column(String(50), nullable=False)
    statut_etablissement = Column(String(50), nullable=False)
    
    def __repr__(self):
        return f"<Etudiant {self.nom} {self.prenom}>"
