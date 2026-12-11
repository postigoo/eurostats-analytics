"""
EuroStats Analytics - Versión mejorada (inspirada en SofaScore)
Interfaz más moderna, cards, pestañas de partido, alineaciones, stats y análisis de cuotas.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random

from config import COMPETITIONS, APP_TITLE, APP_SUBTITLE, DISCLAIMER
from data_sources import get_standings, get_upcoming_fixtures, get_match_odds_sample, has_api_key
from models import analyze_match

# --------------------------------------------------
# Configuración de página
# --------------------------------------------------
st.set_page_config(
    page_title="EuroStats Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# CSS mejorado (look más moderno / tipo SofaScore)
# --------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Header */
    .app-header {
        background: linear-gradient(90deg, #1a1d24 0%, #252a33 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid #2d3340;
    }
    .app-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
    }
    .app-subtitle {
        color: #9aa0a6;
        font-size: 0.95rem;
        margin-top: 0.25rem;
    }

    /* Cards de partido */
    .match-card {
        background: #1a1d24;
        border: 1px solid #2d3340;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.85rem;
        transition: all 0.2s ease;
    }
    .match-card:hover {
        border-color: #3b82f6;
        background: #1f232b;
    }

    .team-name {
        font-weight: 600;
        font-size: 1.05rem;
        color: #ffffff;
    }
    .vs {
        color: #6b7280;
        font-size: 0.9rem;
    }
    .comp-badge {
        background: #2563eb;
        color: white;
        font-size: 0.7rem;
        padding: 0.2rem 0.55rem;
        border-radius: 999px;
        font-weight: 600;
    }
    .time-badge {
        color: #9aa0a6;
        font-size: 0.85rem;
    }

    /* Stats boxes */
    .stat-box {
        background: #1a1d24;
        border: 1px solid #2d3340;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #ffffff;
    }
    .stat-label {
        font-size: 0.8rem;
        color: #9aa0a6;
        margin-top: 0.25rem;
    }

    .disclaimer {
        font-size: 0.8rem;
        color: #6b7280;
        border-top: 1px solid #2d3340;
        padding-top: 1rem;
        margin-top: 2.5rem;
    }

    /* Logo placeholder */
    .team-logo {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: #2d3340;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.85rem;
        color: #e8eaed;
        margin-right: 0.6rem;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Datos de muestra más ricos (alineaciones + stats jugadores)
# --------------------------------------------------
SAMPLE_LINEUPS = {
    "Arsenal vs Chelsea": {
        "home": {
            "formation": "4-3-3",
            "players": [
                {"name": "Raya", "pos": "POR", "rating": 7.2, "number": 22},
                {"name": "White", "pos": "DEF", "rating": 7.0, "number": 4},
                {"name": "Saliba", "pos": "DEF", "rating": 7.4, "number": 2},
                {"name": "Gabriel", "pos": "DEF", "rating": 7.1, "number": 6},
                {"name": "Zinchenko", "pos": "DEF", "rating": 6.9, "number": 35},
                {"name": "Rice", "pos": "MED", "rating": 7.6, "number": 41},
                {"name": "Ødegaard", "pos": "MED", "rating": 7.8, "number": 8},
                {"name": "Havertz", "pos": "MED", "rating": 7.3, "number": 29},
                {"name": "Saka", "pos": "DEL", "rating": 8.1, "number": 7},
                {"name": "Jesus", "pos": "DEL", "rating": 7.0, "number": 9},
                {"name": "Martinelli", "pos": "DEL", "rating": 7.2, "number": 11},
            ]
        },
        "away": {
            "formation": "4-2-3-1",
            "players": [
                {"name": "Sánchez", "pos": "POR", "rating": 6.8, "number": 1},
                {"name": "James", "pos": "DEF", "rating": 7.1, "number": 24},
                {"name": "Disasi", "pos": "DEF", "rating": 6.7, "number": 2},
                {"name": "Colwill", "pos": "DEF", "rating": 6.9, "number": 26},
                {"name": "Cucurella", "pos": "DEF", "rating": 7.0, "number": 3},
                {"name": "Caicedo", "pos": "MED", "rating": 7.3, "number": 25},
                {"name": "Fernández", "pos": "MED", "rating": 7.2, "number": 8},
                {"name": "Palmer", "pos": "MED", "rating": 7.9, "number": 20},
                {"name": "Madueke", "pos": "MED", "rating": 6.8, "number": 11},
                {"name": "Mudryk", "pos": "MED", "rating": 6.6, "number": 10},
                {"name": "Jackson", "pos": "DEL", "rating": 6.9, "number": 15},
            ]
        }
    },
    "Barcelona vs Real Madrid": {
        "home": {
            "formation": "4-3-3",
            "players": [
                {"name": "ter Stegen", "pos": "POR", "rating": 7.0, "number": 1},
                {"name": "Koundé", "pos": "DEF", "rating": 7.2, "number": 23},
                {"name": "Araujo", "pos": "DEF", "rating": 7.4, "number": 4},
                {"name": "Christensen", "pos": "DEF", "rating": 7.1, "number": 15},
                {"name": "Balde", "pos": "DEF", "rating": 7.3, "number": 3},
                {"name": "Pedri", "pos": "MED", "rating": 7.7, "number": 8},
                {"name": "Gavi", "pos": "MED", "rating": 7.5, "number": 6},
                {"name": "de Jong", "pos": "MED", "rating": 7.4, "number": 21},
                {"name": "Yamal", "pos": "DEL", "rating": 8.2, "number": 19},
                {"name": "Lewandowski", "pos": "DEL", "rating": 7.6, "number": 9},
                {"name": "Raphinha", "pos": "DEL", "rating": 7.3, "number": 11},
            ]
        },
        "away": {
            "formation": "4-4-2",
            "players": [
                {"name": "Courtois", "pos": "POR", "rating": 7.1, "number": 1},
                {"name": "Carvajal", "pos": "DEF", "rating": 7.0, "number": 2},
                {"name": "Rüdiger", "pos": "DEF", "rating": 7.3, "number": 22},
                {"name": "Alaba", "pos": "DEF", "rating": 6.9, "number": 4},
                {"name": "Mendy", "pos": "DEF", "rating": 6.8, "number": 23},
                {"name": "Valverde", "pos": "MED", "rating": 7.6, "number": 15},
                {"name": "Camavinga", "pos": "MED", "rating": 7.2, "number": 12},
                {"name": "Bellingham", "pos": "MED", "rating": 8.0, "number": 5},
                {"name": "Rodrygo", "pos": "MED", "rating": 7.4, "number": 11},
                {"name": "Vinícius", "pos": "DEL", "rating": 8.1, "number": 7},
                {"name": "Mbappé", "pos": "DEL", "rating": 7.9, "number": 9},
            ]
        }
    }
}

SAMPLE_MATCH_STATS = {
    "Arsenal vs Chelsea": {
        "possession": [58, 42],
        "shots": [14, 9],
        "shots_on_target": [6, 3],
        "xg": [1.85, 0.92],
        "corners": [7, 4],
        "fouls": [11, 14],
        "yellow": [2, 3],
        "passes": [512, 398],
        "pass_accuracy": [87, 82],
    },
    "Barcelona vs Real Madrid": {
        "possession": [54, 46],
        "shots": [12, 11],
        "shots_on_target": [5, 5],
        "xg": [1.62, 1.48],
        "corners": [5, 6],
        "fouls": [13, 12],
        "yellow": [3, 2],
        "passes": [548, 461],
        "pass_accuracy": [89, 85],
    }
}


def get_team_initials(name: str) -> str:
    parts = name.split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return name[:2].upper()


def render_team_logo(name: str):
    initials = get_team_initials(name)
    return f'<div class="team-logo">{initials}</div>'


# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    st.markdown("### ⚽ EuroStats")
    st.caption("Análisis · Stats · Cuotas")
    st.markdown("---")

    page = st.radio(
        "Navegación",
        ["🏠 Inicio", "📅 Partidos", "📊 Clasificaciones", "🔍 Análisis de partido", "ℹ️ Info"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**Competiciones**")
    for code, info in list(COMPETITIONS.items())[:8]:
        st.caption(f"• {info['name']}")

    st.markdown("---")
    if has_api_key():
        st.success("API conectada")
    else:
        st.info("Modo demo (datos de muestra)")


# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown(f"""
<div class="app-header">
    <p class="app-title">EuroStats Analytics</p>
    <p class="app-subtitle">Big 5 · Eredivisie · Champions · Europa League · Análisis de cuotas</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PÁGINAS
# --------------------------------------------------
if page == "🏠 Inicio":
    st.subheader("Resumen del día")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="stat-box"><div class="stat-value">8</div><div class="stat-label">Competiciones</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="stat-box"><div class="stat-value">5</div><div class="stat-label">Partidos próximos</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="stat-box"><div class="stat-value">Poisson</div><div class="stat-label">Modelo actual</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="stat-box"><div class="stat-value">Demo</div><div class="stat-label">Fuente de datos</div></div>', unsafe_allow_html=True)

    st.markdown("")
    st.markdown("### Próximos partidos destacados")

    fixtures = get_upcoming_fixtures()
    for f in fixtures[:4]:
        comp = COMPETITIONS.get(f["competition"], {}).get("name", f["competition"])
        date_str = f["utcDate"][:16].replace("T", " ")
        odds = get_match_odds_sample(f["homeTeam"], f["awayTeam"])

        st.markdown(f"""
        <div class="match-card">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.6rem;">
                <span class="comp-badge">{comp}</span>
                <span class="time-badge">{date_str}</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="display:flex; align-items:center; flex:1;">
                    {render_team_logo(f['homeTeam'])}
                    <span class="team-name">{f['homeTeam']}</span>
                </div>
                <div style="text-align:center; padding:0 1rem;">
                    <div class="vs">vs</div>
                </div>
                <div style="display:flex; align-items:center; flex:1; justify-content:flex-end;">
                    <span class="team-name">{f['awayTeam']}</span>
                    {render_team_logo(f['awayTeam'])}
                </div>
            </div>
            <div style="margin-top:0.8rem; display:flex; gap:1.5rem; font-size:0.9rem; color:#9aa0a6;">
                <span>1: <b style="color:#fff">{odds['home']}</b></span>
                <span>X: <b style="color:#fff">{odds['draw']}</b></span>
                <span>2: <b style="color:#fff">{odds['away']}</b></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.info("Ve a la pestaña **Partidos** para ver alineaciones, estadísticas detalladas y análisis de valor de las cuotas.")


elif page == "📅 Partidos":
    st.subheader("Próximos partidos")

    selected_comps = st.multiselect(
        "Filtrar competiciones",
        options=list(COMPETITIONS.keys()),
        default=["PL", "PD", "CL", "BL1"],
        format_func=lambda x: COMPETITIONS[x]["name"]
    )

    fixtures = get_upcoming_fixtures()
    if selected_comps:
        fixtures = [f for f in fixtures if f["competition"] in selected_comps]

    if not fixtures:
        st.warning("No hay partidos con los filtros actuales.")
    else:
        for f in fixtures:
            comp = COMPETITIONS.get(f["competition"], {}).get("name", f["competition"])
            date_str = f["utcDate"][:16].replace("T", " ")
            key = f"{f['homeTeam']} vs {f['awayTeam']}"
            odds = get_match_odds_sample(f["homeTeam"], f["awayTeam"])

            with st.expander(f"**{f['homeTeam']}  vs  {f['awayTeam']}**   ·   {comp}   ·   {date_str}", expanded=False):
                tab1, tab2, tab3, tab4 = st.tabs(["Resumen", "Alineaciones", "Estadísticas", "Análisis cuotas"])

                with tab1:
                    c1, c2, c3 = st.columns([2, 1, 2])
                    with c1:
                        st.markdown(f"### {f['homeTeam']}")
                    with c2:
                        st.markdown("### vs")
                    with c3:
                        st.markdown(f"### {f['awayTeam']}")

                    st.write(f"**Competición:** {comp}")
                    st.write(f"**Fecha:** {date_str} UTC")
                    st.write(f"**Estado:** {f['status']}")
                    st.write(f"**Cuotas:** 1 {odds['home']}  |  X {odds['draw']}  |  2 {odds['away']}")

                with tab2:
                    lineup = SAMPLE_LINEUPS.get(key)
                    if lineup:
                        col_h, col_a = st.columns(2)
                        with col_h:
                            st.markdown(f"**{f['homeTeam']}** · {lineup['home']['formation']}")
                            for p in lineup["home"]["players"]:
                                rating_color = "#22c55e" if p["rating"] >= 7.5 else ("#eab308" if p["rating"] >= 7.0 else "#9aa0a6")
                                st.markdown(
                                    f"`{p['number']:2d}`  **{p['name']}**  · {p['pos']}  "
                                    f"<span style='color:{rating_color}'>{p['rating']}</span>",
                                    unsafe_allow_html=True
                                )
                        with col_a:
                            st.markdown(f"**{f['awayTeam']}** · {lineup['away']['formation']}")
                            for p in lineup["away"]["players"]:
                                rating_color = "#22c55e" if p["rating"] >= 7.5 else ("#eab308" if p["rating"] >= 7.0 else "#9aa0a6")
                                st.markdown(
                                    f"`{p['number']:2d}`  **{p['name']}**  · {p['pos']}  "
                                    f"<span style='color:{rating_color}'>{p['rating']}</span>",
                                    unsafe_allow_html=True
                                )
                    else:
                        st.info("Alineaciones de muestra disponibles para Arsenal-Chelsea y Barcelona-Real Madrid.")

                with tab3:
                    stats = SAMPLE_MATCH_STATS.get(key)
                    if stats:
                        st.markdown("#### Estadísticas (proyección / muestra)")
                        metrics = [
                            ("Posesión %", stats["possession"]),
                            ("Tiros", stats["shots"]),
                            ("Tiros a puerta", stats["shots_on_target"]),
                            ("xG", stats["xg"]),
                            ("Córners", stats["corners"]),
                            ("Faltas", stats["fouls"]),
                            ("Tarjetas amarillas", stats["yellow"]),
                            ("Pases", stats["passes"]),
                            ("Precisión pases %", stats["pass_accuracy"]),
                        ]
                        for label, values in metrics:
                            h, a = values
                            total = h + a if label not in ["Posesión %", "Precisión pases %"] else 100
                            st.write(f"**{label}**")
                            c1, c2, c3 = st.columns([2, 4, 2])
                            c1.write(f"{h}")
                            c2.progress(min(h / max(total, 1), 1.0))
                            c3.write(f"{a}")
                    else:
                        st.info("Estadísticas detalladas de muestra disponibles para partidos destacados.")

                with tab4:
                    result = analyze_match(f["homeTeam"], f["awayTeam"], odds)
                    st.markdown("#### Modelo vs Mercado")
                    df = pd.DataFrame({
                        "Resultado": ["Local (1)", "Empate (X)", "Visitante (2)"],
                        "Prob. Modelo": [f"{result['model']['home']}%", f"{result['model']['draw']}%", f"{result['model']['away']}%"],
                        "Prob. Mercado": [f"{result['market']['home']}%", f"{result['market']['draw']}%", f"{result['market']['away']}%"],
                        "Cuota": [odds["home"], odds["draw"], odds["away"]],
                        "EV %": [result["ev"]["home"], result["ev"]["draw"], result["ev"]["away"]],
                    })
                    st.dataframe(df, use_container_width=True, hide_index=True)

                    for outcome, ev in result["ev"].items():
                        label = {"home": "Local", "draw": "Empate", "away": "Visitante"}[outcome]
                        if ev > 5:
                            st.success(f"{label}: EV +{ev}% → el modelo ve valor")
                        elif ev > 0:
                            st.info(f"{label}: EV +{ev}%")
                        else:
                            st.write(f"{label}: EV {ev}%")


elif page == "📊 Clasificaciones":
    st.subheader("Clasificaciones")

    comp = st.selectbox(
        "Selecciona competición",
        options=["PL", "PD", "SA", "BL1", "FL1", "DED"],
        format_func=lambda x: COMPETITIONS[x]["name"]
    )

    table = get_standings(comp)
    if table:
        df = pd.DataFrame(table)
        df = df.rename(columns={
            "position": "#",
            "team": "Equipo",
            "playedGames": "PJ",
            "won": "G",
            "draw": "E",
            "lost": "P",
            "points": "Pts",
            "goalsFor": "GF",
            "goalsAgainst": "GC",
        })
        df["DG"] = df["GF"] - df["GC"]
        cols = ["#", "Equipo", "PJ", "G", "E", "P", "GF", "GC", "DG", "Pts"]
        st.dataframe(df[cols], use_container_width=True, hide_index=True, height=500)
    else:
        st.warning("No se pudieron cargar los datos.")


elif page == "🔍 Análisis de partido":
    st.subheader("Análisis de cuotas y valor")
    st.caption("Modelo Poisson simple comparado con el mercado · Expected Value (EV)")

    col1, col2 = st.columns(2)
    with col1:
        home = st.text_input("Equipo local", value="Arsenal")
        home_str = st.slider("Fuerza ofensiva local", 0.7, 2.2, 1.40, 0.05)
    with col2:
        away = st.text_input("Equipo visitante", value="Chelsea")
        away_str = st.slider("Fuerza ofensiva visitante", 0.7, 2.2, 1.15, 0.05)

    st.markdown("##### Cuotas del mercado")
    c1, c2, c3 = st.columns(3)
    odd_home = c1.number_input("Cuota 1", min_value=1.01, value=1.85, step=0.05, format="%.2f")
    odd_draw = c2.number_input("Cuota X", min_value=1.01, value=3.60, step=0.05, format="%.2f")
    odd_away = c3.number_input("Cuota 2", min_value=1.01, value=4.20, step=0.05, format="%.2f")

    if st.button("Calcular análisis completo", type="primary", use_container_width=True):
        odds = {"home": odd_home, "draw": odd_draw, "away": odd_away}
        result = analyze_match(home, away, odds, home_strength=home_str, away_strength=away_str)

        st.markdown(f"### {home} vs {away}")

        m1, m2, m3 = st.columns(3)
        m1.metric("Prob. Local (modelo)", f"{result['model']['home']}%")
        m2.metric("Prob. Empate (modelo)", f"{result['model']['draw']}%")
        m3.metric("Prob. Visitante (modelo)", f"{result['model']['away']}%")

        st.markdown("#### Comparativa detallada")
        df = pd.DataFrame({
            "Resultado": ["Local", "Empate", "Visitante"],
            "Modelo (%)": [result["model"]["home"], result["model"]["draw"], result["model"]["away"]],
            "Mercado (%)": [result["market"]["home"], result["market"]["draw"], result["market"]["away"]],
            "Cuota": [odd_home, odd_draw, odd_away],
            "EV (%)": [result["ev"]["home"], result["ev"]["draw"], result["ev"]["away"]],
        })
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("#### Interpretación")
        for outcome, ev in result["ev"].items():
            label = {"home": "Local", "draw": "Empate", "away": "Visitante"}[outcome]
            if ev > 8:
                st.success(f"**{label}** → EV muy positivo (**+{ev}%**). El modelo detecta valor claro.")
            elif ev > 2:
                st.info(f"**{label}** → EV positivo (+{ev}%).")
            elif ev > -5:
                st.write(f"**{label}** → EV cercano a cero ({ev}%).")
            else:
                st.write(f"**{label}** → EV negativo ({ev}%).")

        st.caption(f"Goles esperados (λ): Local {result['lambdas']['home']} · Visitante {result['lambdas']['away']}")


elif page == "ℹ️ Info":
    st.subheader("Sobre EuroStats Analytics")
    st.markdown("""
    **Versión mejorada del prototipo**

    **Lo que ya tiene:**
    - Interfaz más moderna (cards, badges, tema oscuro)
    - Navegación clara por pestañas
    - Partidos con 4 pestañas: Resumen · Alineaciones · Estadísticas · Análisis de cuotas
    - Alineaciones + ratings de jugadores (muestra para partidos grandes)
    - Estadísticas avanzadas (posesión, xG, tiros, pases...)
    - Modelo Poisson + Expected Value
    - Clasificaciones

    **Próximas mejoras:**
    - Logos reales de equipos
    - Más partidos con datos ricos
    - Conexión a APIs reales
    - Base de datos histórica
    - Modelo más avanzado
    - Bot de Telegram

    Sigue siendo una **herramienta de análisis**, no un tipster.
    """)

# Footer
st.markdown(f'<p class="disclaimer">{DISCLAIMER}</p>', unsafe_allow_html=True)
