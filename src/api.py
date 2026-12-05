
from __future__ import annotations

"""
API FastAPI de prédiction de churn pour le lab MLOps.

Ce service :
- charge dynamiquement le modèle courant indiqué dans registry/current_model.txt ;
- expose un endpoint /health pour vérifier l'état de l'API et du modèle ;
- expose un endpoint /predict pour faire une prédiction de churn ;
- journalise chaque requête de prédiction dans logs/predictions.log au format JSON.
"""

import json
import time
from pathlib import Path
from typing import Any, Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Constantes de chemin
# ---------------------------------------------------------------------------

ROOT: Path = Path(__file__).resolve().parents[1]
MODELS_DIR: Path = ROOT / "models"
REGISTRY_DIR: Path = ROOT / "registry"
CURRENT_MODEL_PATH: Path = REGISTRY_DIR / "current_model.txt"
LOG_PATH: Path = ROOT / "logs" / "predictions.log"


# ---------------------------------------------------------------------------
# Application FastAPI
# ---------------------------------------------------------------------------

app = FastAPI(title="MLOps Lab 01 - Churn API")


# ---------------------------------------------------------------------------
# Schéma d'entrée (Pydantic)
# ---------------------------------------------------------------------------

class PredictRequest(BaseModel):
    """
    Modèle de requête pour l'endpoint /predict.
    """

    tenure_months: int = Field(..., ge=0, le=200)
    num_complaints: int = Field(..., ge=0, le=50)
    avg_session_minutes: float = Field(..., ge=0.0, le=500.0)
    plan_type: str
    region: str
    request_id: Optional[str] = None


# ---------------------------------------------------------------------------
# Cache de modèle en mémoire
# ---------------------------------------------------------------------------

_model_cache: dict[str, Any] = {"name": None, "model": None}


# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------

def get_current_model_name() -> str:
    """
    Lit le nom du modèle courant dans le fichier de registry.
    """

    if not CURRENT_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Aucun modèle courant. Lancer train.py (avec gate) d'abord."
        )

    name = CURRENT_MODEL_PATH.read_text(encoding="utf-8").strip()

    if not name:
        raise FileNotFoundError(
            "Fichier current_model.txt vide. Aucun modèle activé."
        )

    return name


def load_model_if_needed() -> tuple[str, Any]:
    """
    Charge le modèle courant en mémoire si nécessaire.
    """

    name = get_current_model_name()

    # Si le modèle courant est déjà en cache, on le réutilise.
    if _model_cache["name"] == name and _model_cache["model"] is not None:
        return name, _model_cache["model"]

    # Sinon, chargement depuis le disque.
    path = MODELS_DIR / name

    if not path.exists():
        raise FileNotFoundError(f"Modèle introuvable sur disque : {path}")

    model = joblib.load(path)

    _model_cache["name"] = name
    _model_cache["model"] = model

    return name, model


def log_prediction(payload: dict[str, Any]) -> None:
    """
    Ajoute une ligne de log JSON dans le fichier de prédictions.
    """

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(payload, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Endpoints FastAPI
# ---------------------------------------------------------------------------

@app.get("/health")
def health() -> dict[str, Any]:
    """
    Endpoint de santé de l'API.
    Vérifie qu'un modèle courant est bien configuré.
    """

    try:
        model_name = get_current_model_name()
        return {"status": "ok", "current_model": model_name}

    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


@app.post("/predict")
def predict(req: PredictRequest) -> dict[str, Any]:
    """
    Endpoint de prédiction de churn.

    Retourne :
    - la prédiction binaire ;
    - la probabilité de churn ;
    - la latence d'inférence ;
    - le nom du modèle utilisé ;
    - l'identifiant de requête.
    """

    try:
        model_name, model = load_model_if_needed()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc

    # Normalisation des données d'entrée.
    plan_type = req.plan_type.strip().lower()
    region = req.region.strip().upper()

    if not plan_type or not region:
        raise HTTPException(
            status_code=400,
            detail="plan_type and region must not be empty."
        )

    # Préparation des features.
    features = {
        "tenure_months": req.tenure_months,
        "num_complaints": req.num_complaints,
        "avg_session_minutes": req.avg_session_minutes,
        "plan_type": plan_type,
        "region": region,
    }

    X_df = pd.DataFrame([features])

    # Prédiction et calcul de la latence.
    start = time.perf_counter()

    try:
        proba = float(model.predict_proba(X_df)[0][1])
        pred = int(proba >= 0.5)

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Erreur de prédiction : {exc}",
        ) from exc

    latency_ms = (time.perf_counter() - start) * 1000.0

    # Génération d'un identifiant si nécessaire.
    request_id = req.request_id or f"req_{time.time_ns()}"

    # Construction de la réponse.
    out: dict[str, Any] = {
        "request_id": request_id,
        "model_version": model_name,
        "prediction": pred,
        "probability": round(proba, 6),
        "latency_ms": round(latency_ms, 3),
        "features": features,
        "ts": int(time.time()),
    }

    # Journalisation de la prédiction.
    log_prediction(out)

    return out
