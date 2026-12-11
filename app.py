"""
EuroStats Analytics - Prototipo
Estilo SofaScore enfocado en estadísticas + análisis de cuotas
Big 5 + Eredivisie + Champions + Europa League
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from config import COMPETITIONS, APP_TITLE, APP_SUBTITLE, DISCLAIMER
from data_sources import get_standings, get_upcoming_fixtures, get_match_odds_sample, has_api_key
from models import analyze_match

# ---------- Configuración de página ----------
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Estilos mínimos ----------
st.markdown(
    """
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; margin-bottom: 0.2rem; }
    .sub-header { color: #666; margin-bottom: 1.5rem; }
    .metric-card { background: #f8f9fa; padding: 1rem; border-radius: 8px; }
    .positive { color: #198754; font-weight: 600; }
    .negative { color: #dc3545; }
    .disclaimer { font-size: 0.85rem; color: #888; border-top: 1px solid #eee; padding-top: 1rem; margin-top: 2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
st.sidebar.title("⚽ " + APP_TITLE)
st.sidebar.caption(APP_SUBTITLE)

page = st.sidebar.radio(
    "Navegación",
    ["Inicio", "Próximos partidos", "Clasificaciones", "Análisis de partido", "Sobre el prototipo"],
    index=0,
)

st.sidebar.markdown("---")
st.sidebar.info(
    f"**Fuente de datos:** {'API real (football-data.org)' if has_api_key() else 'Datos de muestra (añade tu API key para datos reales)'}"
)
st.sidebar.markdown(
    """
    **Competiciones incluidas:**
    - Premier League
    - La Liga
    - Serie A
    - Bundesliga
    - Ligue 1
    - Eredivisie
    - Champions League
    - Europa League
    """
)

# ---------- Páginas ----------
if page == "Inicio":
    st.markdown(f'<p class="main-header">{APP_TITLE}</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="sub-header">{APP_SUBTITLE}</p>', unsafe_allow_html=True)

    st.success(
        "Prototipo funcionando. Este es el esqueleto base. "
        "Más adelante conectaremos APIs reales, base de datos y mejoraremos el modelo."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Competiciones", "8+")
    with col2:
        st.metric("Enfoque", "Stats + Cuotas")
    with col3:
        st.metric("Modelo actual", "Poisson simple")

    st.markdown("### Qué puedes hacer ahora")
    st.markdown(
        """
        - Ver **próximos partidos** de las ligas principales
        - Consultar **clasificaciones**
        - Hacer un **análisis de partido** (probabilidades del modelo vs mercado + EV)
        - El sistema está preparado para recibir API keys y una base de datos real
        """
    )

    st.markdown("### Próximos pasos del plan")
    st.markdown(
        """
        1. Añadir tu API key de football-data.org (gratis) → datos reales
        2. Conectar The Odds API → cuotas reales de múltiples casas
        3. Guardar histórico en SQLite / Supabase
        4. Mejorar el modelo (forma reciente, xG, Dixon-Coles)
        5. Añadir fichas de equipo y H2H
        """
    )

elif page == "Próximos partidos":
    st.header("Próximos partidos")

    selected = st.multiselect(
        "Filtrar por competición",
        options=list(COMPETITIONS.keys()),
        default=["PL", "PD", "CL"],
        format_func=lambda x: COMPETITIONS[x]["name"],
    )

    fixtures = get_upcoming_fixtures()
    if selected:
        fixtures = [f for f in fixtures if f["competition"] in selected]

    if not fixtures:
        st.warning("No hay partidos en el filtro actual (o la API no devolvió datos).")
    else:
        for f in fixtures:
            comp_name = COMPETITIONS.get(f["competition"], {}).get("name", f["competition"])
            date_str = f["utcDate"][:16].replace("T", " ")
            with st.expander(f"**{f['homeTeam']} vs {f['awayTeam']}** · {comp_name} · {date_str}"):
                c1, c2, c3 = st.columns(3)
                c1.write(f"**Local:** {f['homeTeam']}")
                c2.write(f"**Visitante:** {f['awayTeam']}")
                c3.write(f"**Estado:** {f['status']}")

                odds = get_match_odds_sample(f["homeTeam"], f["awayTeam"])
                st.write("**Cuotas de referencia (muestra):**")
                st.write(f"1: {odds['home']} | X: {odds['draw']} | 2: {odds['away']}")

                if st.button("Analizar este partido", key=f"btn_{f['id']}"):
                    st.session_state["analyze_home"] = f["homeTeam"]
                    st.session_state["analyze_away"] = f["awayTeam"]
                    st.session_state["analyze_odds"] = odds
                    st.info("Ve a la pestaña **Análisis de partido** para ver el resultado.")

elif page == "Clasificaciones":
    st.header("Clasificaciones")

    comp = st.selectbox(
        "Competición",
        options=["PL", "PD", "SA", "BL1", "FL1", "DED"],
        format_func=lambda x: COMPETITIONS[x]["name"],
    )

    table = get_standings(comp)
    if table:
        df = pd.DataFrame(table)
        df = df.rename(
            columns={
                "position": "Pos",
                "team": "Equipo",
                "playedGames": "PJ",
                "won": "G",
                "draw": "E",
                "lost": "P",
                "points": "Pts",
                "goalsFor": "GF",
                "goalsAgainst": "GC",
            }
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No se pudieron cargar los datos de clasificación.")

elif page == "Análisis de partido":
    st.header("Análisis de partido")
    st.caption("Modelo Poisson simple vs cuotas de mercado · Expected Value (EV)")

    # Valores por defecto desde sesión o manuales
    default_home = st.session_state.get("analyze_home", "Arsenal")
    default_away = st.session_state.get("analyze_away", "Chelsea")
    default_odds = st.session_state.get("analyze_odds", {"home": 1.85, "draw": 3.60, "away": 4.20})

    col1, col2 = st.columns(2)
    with col1:
        home = st.text_input("Equipo local", value=default_home)
        home_str = st.slider("Fuerza ofensiva local (aprox)", 0.6, 2.2, 1.35, 0.05)
    with col2:
        away = st.text_input("Equipo visitante", value=default_away)
        away_str = st.slider("Fuerza ofensiva visitante (aprox)", 0.6, 2.2, 1.15, 0.05)

    st.subheader("Cuotas del mercado")
    c1, c2, c3 = st.columns(3)
    odd_home = c1.number_input("Cuota 1 (local)", min_value=1.01, value=float(default_odds["home"]), step=0.05)
    odd_draw = c2.number_input("Cuota X", min_value=1.01, value=float(default_odds["draw"]), step=0.05)
    odd_away = c3.number_input("Cuota 2 (visitante)", min_value=1.01, value=float(default_odds["away"]), step=0.05)

    if st.button("Calcular análisis", type="primary"):
        odds = {"home": odd_home, "draw": odd_draw, "away": odd_away}
        result = analyze_match(home, away, odds, home_strength=home_str, away_strength=away_str)

        st.markdown(f"### {home} vs {away}")

        m1, m2, m3 = st.columns(3)
        m1.metric("Modelo - Local", f"{result['model']['home']}%")
        m2.metric("Modelo - Empate", f"{result['model']['draw']}%")
        m3.metric("Modelo - Visitante", f"{result['model']['away']}%")

        st.markdown("#### Comparación con el mercado")
        comp_df = pd.DataFrame(
            {
                "Resultado": ["Local", "Empate", "Visitante"],
                "Prob. Modelo (%)": [result["model"]["home"], result["model"]["draw"], result["model"]["away"]],
                "Prob. Mercado (%)": [result["market"]["home"], result["market"]["draw"], result["market"]["away"]],
                "Cuota": [result["odds"]["home"], result["odds"]["draw"], result["odds"]["away"]],
                "EV (%)": [result["ev"]["home"], result["ev"]["draw"], result["ev"]["away"]],
            }
        )
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        st.markdown("#### Interpretación rápida")
        for outcome, ev in result["ev"].items():
            label = {"home": "Local", "draw": "Empate", "away": "Visitante"}[outcome]
            if ev > 5:
                st.success(f"**{label}**: EV positivo alto ({ev}%). El modelo ve más valor que el mercado.")
            elif ev > 0:
                st.info(f"**{label}**: EV ligeramente positivo ({ev}%).")
            else:
                st.write(f"**{label}**: EV negativo o neutro ({ev}%).")

        st.caption(
            f"Lambdas estimados → Goles esperados local: {result['lambdas']['home']} | "
            f"visitante: {result['lambdas']['away']}"
        )

elif page == "Sobre el prototipo":
    st.header("Sobre este prototipo")
    st.markdown(
        """
        ### Objetivo
        Crear una herramienta tipo SofaScore pero más orientada a **estadísticas profundas** 
        y **análisis de cuotas** (probabilidad del modelo vs mercado + Expected Value), 
        centrada en las grandes ligas europeas y competiciones de primer nivel.

        ### Estado actual
        - Interfaz funcional con Streamlit
        - Clasificaciones y partidos (muestra o API real)
        - Modelo Poisson básico + cálculo de EV
        - Estructura lista para crecer

        ### Plan de evolución
        1. **Ahora** → Prototipo usable (este)
        2. **Corto plazo** → API keys reales + más partidos
        3. **Medio plazo** → Base de datos (SQLite → Supabase) + histórico
        4. **Siguiente** → Forma reciente, xG, Dixon-Coles, fichas de equipo
        5. **Más adelante** → Bot de Telegram o versión web más completa

        ### Cómo aportar datos reales
        1. Regístrate gratis en [football-data.org](https://www.football-data.org/)
        2. Copia tu token
        3. Crea un archivo `.env` en esta carpeta con:
           ```
           FOOTBALL_DATA_API_KEY=tu_token_aqui
           ```
        4. Reinicia la app

        Para cuotas reales: [The Odds API](https://the-odds-api.com/) (500 créditos/mes gratis).
        """
    )

# ---------- Footer ----------
st.markdown(f'<p class="disclaimer">{DISCLAIMER}</p>', unsafe_allow_html=True)
