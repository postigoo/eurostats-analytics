"""
Modelos de probabilidad simples.
Empezamos con Poisson básico. Más adelante se puede mejorar con Dixon-Coles,
xG, forma reciente, etc.
"""

import math
from typing import Dict, Tuple
import numpy as np
from scipy.stats import poisson


def implied_probability(odds: float) -> float:
    """Probabilidad implícita a partir de cuota decimal (sin quitar margen)."""
    if odds <= 1.0:
        return 0.0
    return 1.0 / odds


def remove_overround(probs: Dict[str, float]) -> Dict[str, float]:
    """Normaliza probabilidades quitando el margen de la casa (overround)."""
    total = sum(probs.values())
    if total == 0:
        return probs
    return {k: v / total for k, v in probs.items()}


def poisson_match_probs(
    home_attack: float = 1.4,
    away_attack: float = 1.1,
    home_defense: float = 1.0,
    away_defense: float = 1.2,
    home_advantage: float = 0.25,
    max_goals: int = 8,
) -> Dict[str, float]:
    """
    Modelo Poisson muy simple.
    En un sistema real estos parámetros se estiman de datos históricos / xG.
    """
    lambda_home = home_attack * away_defense * (1 + home_advantage)
    lambda_away = away_attack * home_defense

    # Matriz de resultados
    home_win = 0.0
    draw = 0.0
    away_win = 0.0

    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            p = poisson.pmf(i, lambda_home) * poisson.pmf(j, lambda_away)
            if i > j:
                home_win += p
            elif i == j:
                draw += p
            else:
                away_win += p

    total = home_win + draw + away_win
    return {
        "home": home_win / total,
        "draw": draw / total,
        "away": away_win / total,
        "lambda_home": lambda_home,
        "lambda_away": lambda_away,
    }


def expected_value(model_prob: float, odds: float) -> float:
    """EV = (prob * odds) - 1. Positivo = value teórico."""
    return (model_prob * odds) - 1.0


def analyze_match(
    home_team: str,
    away_team: str,
    odds: Dict[str, float],
    home_strength: float = 1.3,
    away_strength: float = 1.1,
) -> Dict:
    """
    Análisis completo de un partido.
    strength se puede sustituir después por rating Elo / xG / forma.
    """
    model = poisson_match_probs(
        home_attack=home_strength,
        away_attack=away_strength,
        home_defense=1.0 / max(away_strength, 0.5),
        away_defense=1.0 / max(home_strength, 0.5),
    )

    market_raw = {
        "home": implied_probability(odds["home"]),
        "draw": implied_probability(odds["draw"]),
        "away": implied_probability(odds["away"]),
    }
    market = remove_overround(market_raw)

    analysis = {
        "model": {
            "home": round(model["home"] * 100, 1),
            "draw": round(model["draw"] * 100, 1),
            "away": round(model["away"] * 100, 1),
        },
        "market": {
            "home": round(market["home"] * 100, 1),
            "draw": round(market["draw"] * 100, 1),
            "away": round(market["away"] * 100, 1),
        },
        "odds": odds,
        "ev": {
            "home": round(expected_value(model["home"], odds["home"]) * 100, 1),
            "draw": round(expected_value(model["draw"], odds["draw"]) * 100, 1),
            "away": round(expected_value(model["away"], odds["away"]) * 100, 1),
        },
        "lambdas": {
            "home": round(model["lambda_home"], 2),
            "away": round(model["lambda_away"], 2),
        },
    }
    return analysis
