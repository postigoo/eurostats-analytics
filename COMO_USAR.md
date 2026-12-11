# CÓMO TENER LA PÁGINA FUNCIONANDO AHORA MISMO

No hay más vueltas. Aquí tienes las dos formas:

---

## OPCIÓN 1 – En tu ordenador (2 minutos)

Abre la terminal / PowerShell / CMD y escribe exactamente:

```bash
cd ruta/donde/está/football_analytics_proto
pip install -r requirements.txt
streamlit run app.py
```

Se abrirá solo en tu navegador (normalmente http://localhost:8501).

Eso es la página web funcionando en tu máquina.

---

## OPCIÓN 2 – Página web pública GRATIS (la que quieres)

Vas a tener un enlace tipo:
`https://tu-nombre-app.streamlit.app`

### Pasos exactos (hazlos en orden):

1. Crea una cuenta gratis en GitHub (si no tienes): https://github.com/signup

2. Crea un repositorio nuevo:
   - Entra en GitHub → botón verde "New"
   - Nombre: `eurostats-analytics` (o el que quieras)
   - Déjalo Público
   - NO marques "Add README"
   - Create repository

3. Sube los archivos del proyecto:
   - En la carpeta `football_analytics_proto` abre terminal y escribe:

```bash
git init
git add .
git commit -m "primer prototipo"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/eurostats-analytics.git
git push -u origin main
```

(Cambia TU_USUARIO por tu nombre de GitHub)

4. Despliega en Streamlit Cloud (gratis):
   - Ve a: https://share.streamlit.io
   - Inicia sesión con tu cuenta de GitHub
   - Botón "New app"
   - Repository: elige el que acabas de crear
   - Branch: main
   - Main file path: `app.py`
   - Click "Deploy"

5. Espera 1-2 minutos. Te dará un enlace público permanente.

Ese enlace es tu página web. Puedes compartirlo.

---

## Si quieres un BOT de Telegram en vez de (o además de) la página

Dímelo ahora y te creo el código del bot en los próximos minutos.
El bot también se puede hostear gratis.

---

## Importante

- La página funciona ya con datos de muestra.
- Cuando quieras datos reales solo añades la API key gratuita de football-data.org en un archivo `.env`.
- No te voy a dejar tirado. Este es el esqueleto base y lo vamos mejorando encima.

Cualquier error que te salga, cópialo y pégamelo. Lo solucionamos al momento.
