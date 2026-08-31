from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# 🔐 CORRECTION : Utilisation de la méthode standard load_dotenv
from dotenv import load_dotenv
load_dotenv()  # Cherche et charge automatiquement votre .env en local

from routes import Etudiants

# Importation des gestionnaires d'erreurs de slowapi
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

# 🛠️ ON IMPORTE LE LIMITER DEPUIS DATABASE
from database import limiter 
from routes.Etudiants import load_data_into_ram, BACHELIERS_CACHE

# 1. Gestionnaire de cycle de vie (RAM)
@asynccontextmanager
async def lifespan(app: FastAPI):
    load_data_into_ram()  # Charge les bacheliers au démarrage
    yield
    BACHELIERS_CACHE.clear()  # Libère la mémoire à l'arrêt

# 2. Initialisation de l'application
app = FastAPI(lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# 3. Configuration CORS
# origins = [
#     "http://localhost:3000",
#     "http://127.0.0.1:3000",
#     "http://192.168.3.104:3000"
#     "https://sosup-frontend-iqys.vercel.app"
# ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root_get():
    return {"Hello": "World"}

# 4. Inclusion de votre routeur
app.include_router(Etudiants.router)
