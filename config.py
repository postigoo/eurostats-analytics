"""
Configuración central del prototipo.
Competiciones enfocadas: Big 5 + Eredivisie + Champions + Europa League + copas principales.
"""

# IDs de football-data.org (free tier)
COMPETITIONS = {
    "PL": {"name": "Premier League", "country": "England", "id": "PL", "type": "league"},
    "PD": {"name": "La Liga", "country": "Spain", "id": "PD", "type": "league"},
    "SA": {"name": "Serie A", "country": "Italy", "id": "SA", "type": "league"},
    "BL1": {"name": "Bundesliga", "country": "Germany", "id": "BL1", "type": "league"},
    "FL1": {"name": "Ligue 1", "country": "France", "id": "FL1", "type": "league"},
    "DED": {"name": "Eredivisie", "country": "Netherlands", "id": "DED", "type": "league"},
    "CL": {"name": "Champions League", "country": "Europe", "id": "CL", "type": "cup"},
    "EL": {"name": "Europa League", "country": "Europe", "id": "EL", "type": "cup"},
    # Copas nacionales se pueden añadir después (Copa del Rey, FA Cup, etc.)
}

# Para The Odds API (keys de sport)
ODDS_SPORT_KEYS = {
    "PL": "soccer_epl",
    "PD": "soccer_spain_la_liga",
    "SA": "soccer_italy_serie_a",
    "BL1": "soccer_germany_bundesliga",
    "FL1": "soccer_france_ligue_one",
    "DED": "soccer_netherlands_eredivisie",
    "CL": "soccer_uefa_champs_league",
    "EL": "soccer_uefa_europa_league",
}

# Colores y branding simple
APP_TITLE = "EuroStats Analytics"
APP_SUBTITLE = "Análisis estadístico y de cuotas · Big 5 + Eredivisie + Europa"
DISCLAIMER = (
    "Esta herramienta es solo para análisis estadístico y educativo. "
    "No constituye consejo de apuestas ni garantía de resultados. "
    "Las apuestas implican riesgo de pérdida. Juega con responsabilidad."
)
