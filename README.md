# Tweets recuperados en WayBack Machine

Aplicación en Streamlit para **consultar tweets que fueron archivados por la
[Wayback Machine](https://web.archive.org/) y que ya no están disponibles en Twitter** (hoy X).

Reúne 26.577 mensajes de 40 cuentas de diputados y diputadas de Vox. Cada tuit enlaza a su
captura original en la Wayback Machine, que es la fuente verificable.

## Qué incluye

- Buscador por texto, @usuario, nombre o ID. No distingue mayúsculas ni tildes; con varias
  palabras deben aparecer todas y entre comillas busca la frase exacta.
- **Categoría por año**: filtro «Año» en la barra lateral (uno o varios) y pestaña «Por año»
  con el recuento de tuits propios y retuits. El año se deduce del ID del tuit; los 135 mensajes
  con IDs anteriores a noviembre de 2010 aparecen como «Sin fecha». Ninguno de ellos tiene texto
  recuperado, así que solo se ven con «Sin texto» activado.
- Filtros por cuenta, «Incluir RT», «Sin texto», rango de fechas y orden.
- Tarjetas con avatar, imágenes y enlace «Ver captura en Wayback».
- Descarga en CSV de los tuits filtrados.
- Resumen por cuenta, nota de método y aviso legal (también al entrar).

No hay clasificaciones temáticas ni etiquetas: los mensajes se muestran tal cual.

## Estructura

| Archivo | Para qué |
|---|---|
| `app.py` | La aplicación |
| `data/tuits.parquet` | Los datos (3 MB) |
| `requirements.txt` | Dependencias de Python |
| `.streamlit/config.toml` | Tema claro y opciones para el público |

## Probar en local

Requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en http://localhost:8501.

## Publicar en GitHub

Desde esta carpeta:

```bash
git init
git add .
git commit -m "Tweets recuperados en WayBack Machine"
git branch -M main
git remote add origin https://github.com/<usuario>/<repositorio>.git
git push -u origin main
```

Comprueba que se sube la carpeta oculta `.streamlit/`.

## Desplegar en Streamlit Community Cloud

1. Entra en https://share.streamlit.io con tu cuenta de GitHub.
2. *Create app* → *Deploy a public app from GitHub*.
3. Elige el repositorio, la rama `main` y `app.py` como *Main file path*.
4. En *Advanced settings*, selecciona Python 3.12.
5. *Deploy*. La primera vez tarda un par de minutos en instalar las dependencias.

Cada `git push` a `main` actualiza la aplicación automáticamente.

## Actualizar los datos

Sustituye `data/tuits.parquet` por uno nuevo con las mismas columnas y haz `git push`:

| Columna | Tipo | Contenido |
|---|---|---|
| `id` | texto | ID del tuit |
| `handle` | texto | Cuenta, sin @ |
| `nombre` | texto | Nombre que se muestra |
| `fecha` | fecha | Publicación (deducida del ID) |
| `es_rt` | booleano | Es un retuit |
| `texto` | texto | Texto de la captura |
| `respuesta_a` | texto | «Replying to …», si lo hay |
| `archive_url` | texto | Captura en web.archive.org |
| `archive_fecha` | fecha | Fecha de la captura |
| `avatar_url` | texto | Avatar (pbs.twimg.com) |
| `imagenes` | lista de texto | Imágenes adjuntas |

## Aviso legal

Proyecto periodístico independiente, sin afiliación con X Corp., Twitter ni Internet Archive.
Publicar un mensaje no implica imputar delito alguno a su autor. El texto completo del aviso está
en la pestaña «Aviso legal» de la aplicación.
