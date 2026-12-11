# EuroStats Analytics – Prototipo

Herramienta de análisis estadístico y de cuotas enfocada en las grandes ligas europeas  
(Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie + Champions League y Europa League).

**No es un tipster.** Es un panel de estadísticas + comparación modelo vs mercado.

---

## Cómo arrancar YA (2 minutos)

```bash
cd football_analytics_proto
pip install -r requirements.txt
streamlit run app.py
```

Se abrirá en el navegador. Funciona **sin API keys** gracias a datos de muestra realistas.

---

## Plan de acción completo

### Fase 0 – Prototipo base (HECHO)
- [x] Estructura del proyecto
- [x] Interfaz Streamlit (Inicio, Partidos, Clasificaciones, Análisis)
- [x] Modelo Poisson simple + Expected Value
- [x] Datos de muestra para que funcione offline
- [x] Preparado para API keys y base de datos

### Fase 1 – Datos reales (1-3 días)
1. Crear cuenta gratis en [football-data.org](https://www.football-data.org/) → obtener token
2. Crear archivo `.env`:
   ```
   FOOTBALL_DATA_API_KEY=tu_token
   ```
3. (Opcional) Cuenta en [The Odds API](https://the-odds-api.com/) (500 créditos/mes gratis)
4. Actualizar `data_sources.py` para usar The Odds API en cuotas reales
5. Probar que standings y fixtures salen reales

### Fase 2 – Base de datos (3-7 días)
- Añadir SQLite local (o Supabase free) para:
  - Guardar partidos históricos
  - Guardar cuotas del día
  - Guardar resultados del modelo (para track record)
- Script de actualización diaria (cron o GitHub Actions)

### Fase 3 – Mejorar el modelo (1-2 semanas)
- Forma reciente (últimos 5-10 partidos)
- xG (Understat o datasets abiertos)
- Dixon-Coles (corrige empates bajos)
- Ratings simples tipo Elo
- Calibración de probabilidades

### Fase 4 – UX y funcionalidades
- Ficha de equipo (stats, forma, próximos)
- H2H detallado
- Filtros avanzados
- Histórico de value (¿el modelo acierta?)
- Posible bot de Telegram que envíe resúmenes

### Fase 5 – Producción ligera
- Deploy en Streamlit Cloud / Render
- Dominio propio (opcional)
- Disclaimers legales claros
- Posible versión más profesional con Next.js + FastAPI

---

## Estructura del proyecto

```
football_analytics_proto/
├── app.py              # Interfaz principal Streamlit
├── config.py           # Competiciones y constantes
├── data_sources.py     # Obtención de datos (API + fallback)
├── models.py           # Poisson + EV
├── requirements.txt
├── .env.example
└── README.md
```

---

## Disclaimer importante

Esta herramienta es **educativa y de análisis**.  
No ofrece consejos de apuestas ni garantiza resultados.  
Las apuestas deportivas conllevan riesgo de pérdida de dinero.  
Juega solo con dinero que puedas permitirte perder y respeta la legislación de tu país.

---

## Siguiente paso inmediato

1. Ejecuta `streamlit run app.py`
2. Explora las pestañas
3. Cuando quieras datos reales, añade la API key de football-data.org
4. Dime qué quieres mejorar primero (más ligas, mejor modelo, base de datos, bot, etc.) y lo implementamos.
