"""
Capa de datos. 
- Usa football-data.org cuando hay API key.
- Fallback a datos de muestra realistas para que el prototipo funcione YA.
- Preparado para añadir SQLite / Postgres más adelante.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any

import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

FOOTBALL_DATA_BASE = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": os.getenv("FOOTBALL_DATA_API_KEY", "")}

# ---------- Datos de muestra (para que funcione sin keys) ----------
SAMPLE_STANDINGS = {
    "PL": [
        {"position": 1, "team": "Arsenal", "playedGames": 16, "won": 11, "draw": 3, "lost": 2, "points": 36, "goalsFor": 35, "goalsAgainst": 15},
        {"position": 2, "team": "Manchester City", "playedGames": 16, "won": 10, "draw": 4, "lost": 2, "points": 34, "goalsFor": 38, "goalsAgainst": 18},
        {"position": 3, "team": "Liverpool", "playedGames": 16, "won": 9, "draw": 5, "lost": 2, "points": 32, "goalsFor": 32, "goalsAgainst": 16},
        {"position": 4, "team": "Aston Villa", "playedGames": 16, "won": 9, "draw": 3, "lost": 4, "points": 30, "goalsFor": 28, "goalsAgainst": 20},
        {"position": 5, "team": "Tottenham", "playedGames": 16, "won": 8, "draw": 4, "lost": 4, "points": 28, "goalsFor": 30, "goalsAgainst": 22},
    ],
    "PD": [
        {"position": 1, "team": "Barcelona", "playedGames": 16, "won": 12, "draw": 2, "lost": 2, "points": 38, "goalsFor": 40, "goalsAgainst": 14},
        {"position": 2, "team": "Real Madrid", "playedGames": 16, "won": 11, "draw": 3, "lost": 2, "points": 36, "goalsFor": 35, "goalsAgainst": 15},
        {"position": 3, "team": "Atlético Madrid", "playedGames": 16, "won": 9, "draw": 5, "lost": 2, "points": 32, "goalsFor": 28, "goalsAgainst": 16},
        {"position": 4, "team": "Athletic Club", "playedGames": 16, "won": 8, "draw": 4, "lost": 4, "points": 28, "goalsFor": 25, "goalsAgainst": 18},
        {"position": 5, "team": "Real Sociedad", "playedGames": 16, "won": 7, "draw": 5, "lost": 4, "points": 26, "goalsFor": 22, "goalsAgainst": 19},
    ],
}

SAMPLE_FIXTURES = [
    {
        "id": 1,
        "competition": "PL",
        "homeTeam": "Arsenal",
        "awayTeam": "Chelsea",
        "utcDate": (datetime.utcnow() + timedelta(days=1)).isoformat() + "Z",
        "status": "SCHEDULED",
        "homeOdds": 1.85,
        "drawOdds": 3.60,
        "awayOdds": 4.20,
    },
    {
        "id": 2,
        "competition": "PD",
        "homeTeam": "Barcelona",
        "awayTeam": "Real Madrid",
        "utcDate": (datetime.utcnow() + timedelta(days=2)).isoformat() + "Z",
        "status": "SCHEDULED",
        "homeOdds": 2.10,
        "drawOdds": 3.40,
        "awayOdds": 3.50,
    },
    {
        "id": 3,
        "competition": "BL1",
        "homeTeam": "Bayern Munich",
        "awayTeam": "Borussia Dortmund",
        "utcDate": (datetime.utcnow() + timedelta(days=1, hours=6)).isoformat() + "Z",
        "status": "SCHEDULED",
        "homeOdds": 1.70,
        "drawOdds": 4.00,
        "awayOdds": 4.50,
    },
    {
        "id": 4,
        "competition": "SA",
        "homeTeam": "Inter",
        "awayTeam": "Juventus",
        "utcDate": (datetime.utcnow() + timedelta(days=3)).isoformat() + "Z",
        "status": "SCHEDULED",
        "homeOdds": 2.00,
        "drawOdds": 3.30,
        "awayOdds": 3.80,
    },
    {
        "id": 5,
        "competition": "CL",
        "homeTeam": "Manchester City",
        "awayTeam": "Bayern Munich",
        "utcDate": (datetime.utcnow() + timedelta(days=4)).isoformat() + "Z",
        "status": "SCHEDULED",
        "homeOdds": 2.25,
        "drawOdds": 3.50,
        "awayOdds": 3.10,
    },
]


def has_api_key() -> bool:
    key = os.getenv("FOOTBALL_DATA_API_KEY", "")
    return bool(key and key != "tu_key_de_football-data.org")


def get_standings(competition_code: str) -> List[Dict]:
    """Obtiene clasificación. Usa API si hay key, sino muestra."""
    if has_api_key():
        try:
            url = f"{FOOTBALL_DATA_BASE}/competitions/{competition_code}/standings"
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 200:
                data = r.json()
                table = data.get("standings", [{}])[0].get("table", [])
                return [
                    {
                        "position": row["position"],
                        "team": row["team"]["name"],
                        "playedGames": row["playedGames"],
                        "won": row["won"],
                        "draw": row["draw"],
                        "lost": row["lost"],
                        "points": row["points"],
                        "goalsFor": row["goalsFor"],
                        "goalsAgainst": row["goalsAgainst"],
                    }
                    for row in table
                ]
        except Exception as e:
            print(f"Error API standings: {e}")
    # Fallback
    return SAMPLE_STANDINGS.get(competition_code, SAMPLE_STANDINGS.get("PL", []))


def get_upcoming_fixtures(competition_code: Optional[str] = None, days: int = 14) -> List[Dict]:
    """Próximos partidos. API o muestra."""
    if has_api_key():
        try:
            date_from = datetime.utcnow().date().isoformat()
            date_to = (datetime.utcnow() + timedelta(days=days)).date().isoformat()
            url = f"{FOOTBALL_DATA_BASE}/matches"
            params = {"dateFrom": date_from, "dateTo": date_to, "status": "SCHEDULED"}
            if competition_code:
                params["competitions"] = competition_code
            r = requests.get(url, headers=HEADERS, params=params, timeout=10)
            if r.status_code == 200:
                matches = r.json().get("matches", [])
                result = []
                for m in matches:
                    result.append({
                        "id": m["id"],
                        "competition": m["competition"]["code"],
                        "homeTeam": m["homeTeam"]["name"],
                        "awayTeam": m["awayTeam"]["name"],
                        "utcDate": m["utcDate"],
                        "status": m["status"],
                        "homeOdds": None,
                        "drawOdds": None,
                        "awayOdds": None,
                    })
                return result
        except Exception as e:
            print(f"Error API fixtures: {e}")
    # Fallback
    if competition_code:
        return [f for f in SAMPLE_FIXTURES if f["competition"] == competition_code]
    return SAMPLE_FIXTURES


def get_match_odds_sample(home: str, away: str) -> Dict[str, float]:
    """Cuotas de ejemplo (en producción vendrían de The Odds API)."""
    # Buscar en sample
    for f in SAMPLE_FIXTURES:
        if f["homeTeam"] == home and f["awayTeam"] == away:
            return {
                "home": f.get("homeOdds", 2.0),
                "draw": f.get("drawOdds", 3.4),
                "away": f.get("awayOdds", 3.5),
            }
    return {"home": 2.10, "draw": 3.40, "away": 3.40}
