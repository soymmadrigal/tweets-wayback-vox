"""Tweets recuperados en WayBack Machine: visor de tuits borrados de diputados de Vox.

Consulta tweets archivados por la Wayback Machine (https://web.archive.org/) que ya no están
disponibles en Twitter. Lee data/tuits.parquet. Pensado para Streamlit Community Cloud.
"""

import html
import math
import re
import unicodedata
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data" / "tuits.parquet"
TITLE = "Tweets recuperados en WayBack Machine"
PAGE_SIZE = 25
SIN_FECHA = "Sin fecha"
WAYBACK = "https://web.archive.org/"

st.set_page_config(page_title=TITLE, page_icon="🗂️", layout="wide", initial_sidebar_state="expanded")

# ---------------------------------------------------------------- estilos
# Recuerda a una red social de microblogging (tarjetas, avatar redondo, azul), sin logotipos,
# nombres ni tipografías de X/Twitter.
st.markdown(
    """
<style>
:root{--tf-blue:#1a8cd8;--tf-line:rgba(127,127,127,.25);--tf-muted:#71767b;--tf-red:#d1242f}
.block-container{max-width:1100px;padding-top:2.2rem}
.tf-brand{display:flex;align-items:center;gap:12px;margin-bottom:.2rem}
.tf-logo{width:40px;height:40px;border-radius:50%;background:var(--tf-blue);display:grid;place-items:center;color:#fff;font-weight:800;font-size:18px;flex:none}
.tf-brand h1{font-size:1.65rem;margin:0;padding:0;line-height:1.2}
.tf-sub{color:var(--tf-muted);margin:0 0 .8rem 52px;font-size:.95rem}
.tf-feed{border:1px solid var(--tf-line);border-radius:16px;overflow:hidden}
.tf-card{display:grid;grid-template-columns:48px minmax(0,1fr);gap:12px;padding:14px 16px;border-bottom:1px solid var(--tf-line)}
.tf-card:last-child{border-bottom:0}
.tf-card:hover{background:rgba(127,127,127,.05)}
.tf-av{position:relative;width:48px;height:48px;border-radius:50%;background:#536471;color:#fff;display:grid;place-items:center;font-weight:700;font-size:19px;overflow:hidden}
.tf-av i{position:absolute;inset:0;background:center/cover no-repeat}
.tf-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 6px;line-height:1.3}
.tf-name{font-weight:700}
.tf-meta{color:var(--tf-muted);font-size:.92rem}
.tf-badges{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.tf-b{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.72rem;font-weight:700;letter-spacing:.02em}
.tf-del{background:var(--tf-red);color:#fff}
.tf-rt{border:1px solid var(--tf-line);color:var(--tf-muted)}
.tf-reply{color:var(--tf-muted);font-size:.9rem;margin-top:2px}
.tf-text{margin-top:4px;overflow-wrap:anywhere;font-size:1.02rem;line-height:1.45}
.tf-text.tf-missing{font-style:italic;color:var(--tf-muted)}
.tf-text mark{background:rgba(26,140,216,.22);color:inherit;border-radius:3px;padding:0 1px}
.tf-media{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;margin-top:10px;border-radius:14px;overflow:hidden;border:1px solid var(--tf-line)}
.tf-media.one{grid-template-columns:1fr}
.tf-media img{width:100%;height:100%;max-height:260px;object-fit:cover;display:block;background:rgba(127,127,127,.12)}
.tf-foot{display:flex;gap:18px;flex-wrap:wrap;margin-top:10px;font-size:.88rem;color:var(--tf-muted)}
.tf-foot a{color:var(--tf-blue);text-decoration:none;font-weight:600}
.tf-foot a:hover{text-decoration:underline}
.tf-notice{border:1px solid var(--tf-line);border-left:4px solid var(--tf-blue);border-radius:10px;padding:10px 14px;font-size:.88rem;color:var(--tf-muted);margin:.4rem 0 1rem}
.tf-footer{margin-top:2rem;padding-top:1rem;border-top:1px solid var(--tf-line);font-size:.8rem;color:var(--tf-muted)}
@media(max-width:640px){.tf-card{grid-template-columns:40px minmax(0,1fr);padding:12px}.tf-av{width:40px;height:40px}.tf-badges{margin-left:0}.tf-media{grid-template-columns:1fr}.tf-sub{margin-left:0}}
</style>
""",
    unsafe_allow_html=True,
)

AVISO_LEGAL = """
**Finalidad.** Este sitio sirve para **consultar tweets que fueron archivados por la
[Wayback Machine](https://web.archive.org/) y que ya no están disponibles en Twitter** (hoy X).
Tiene una finalidad exclusivamente informativa, periodística y de investigación, al amparo del
derecho a comunicar y recibir información veraz (art. 20.1.d de la Constitución Española). Reúne
mensajes que cargos públicos difundieron públicamente en su cuenta y que después dejaron de estar
disponibles.

**Origen de los datos.** Todos los mensajes proceden de copias públicas conservadas por la
[Wayback Machine](https://web.archive.org/) de Internet Archive. Cada mensaje enlaza a su captura original,
que es la fuente verificable: ante cualquier discrepancia, prevalece la captura. La recuperación
es automática y puede contener errores, omisiones o mensajes incompletos.

**Sin afiliación.** Este sitio no está afiliado, patrocinado ni respaldado por X Corp., Twitter
ni Internet Archive. Las marcas, nombres e imágenes citados pertenecen a sus titulares y se
mencionan solo para identificar la fuente. El diseño es propio y no reproduce la interfaz de X.

**Sin imputación de delitos.** La publicación de un mensaje no implica afirmar que su autor
haya cometido delito alguno. Rige la presunción de inocencia: solo los tribunales pueden
calificar penalmente una conducta. Que un mensaje se haya borrado no supone por sí mismo
reconocimiento de nada.

**Sin valoraciones.** Los mensajes se muestran tal y como figuran en la captura archivada, sin
etiquetas, clasificaciones temáticas ni comentarios añadidos. La única agrupación es por año de
publicación, que se deduce del identificador del mensaje. Este sitio no emite juicio alguno sobre su
contenido ni sobre sus autores.

**Contenido sensible.** Algunos mensajes contienen lenguaje ofensivo, discriminatorio o
violento. Se reproducen sin modificar por su interés informativo; su difusión aquí no supone
compartir ni respaldar su contenido.

**Imágenes y avatares.** Se cargan directamente desde los servidores de la red social; algunas
ya no existen y pueden aparecer vacías. Este sitio no las almacena.

**Datos personales.** Solo se incluyen mensajes publicados por cargos públicos en el ejercicio
de su actividad pública. Las menciones a terceros aparecen tal y como figuran en el mensaje
original.

**Responsabilidad.** La información se ofrece «tal cual», sin garantía de exactitud o
integridad. Quien reutilice estos datos es responsable de verificarlos antes de publicarlos.
"""


# ---------------------------------------------------------------- datos
def norm(s: str) -> str:
    """Minúsculas y sin tildes, para buscar sin importar acentos."""
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


# cache_resource: un único DataFrame compartido por todas las sesiones (cache_data lo copiaría
# en cada rerun de cada usuario). No se modifica nunca en sitio.
@st.cache_resource(show_spinner="Cargando tuits…")
def load() -> pd.DataFrame:
    df = pd.read_parquet(DATA)
    df["sin_texto"] = df["texto"].str.strip().isin(["", "[Contenido no recuperable]"])
    df["_busca"] = (df["texto"] + " @" + df["handle"] + " " + df["nombre"] + " " + df["id"]).map(norm)
    df["_orden"] = range(len(df))
    # Categoría por año de publicación (la fecha sale del ID del tuit)
    df["anio"] = df["fecha"].dt.year.map(lambda y: SIN_FECHA if pd.isna(y) else str(int(y)))
    return df


_URL_OK = re.compile(r"^https://(web\.archive\.org|pbs\.twimg\.com|abs\.twimg\.com)/[^\s\"'()<>\\]*$")


def safe_url(u) -> str:
    """Solo URLs https de los dominios esperados y sin caracteres que rompan atributos o CSS."""
    return u if isinstance(u, str) and _URL_OK.match(u) else ""


def label(h, info):
    return f"{info.get(h, '')} (@{h})"


# ---------------------------------------------------------------- aviso inicial
@st.dialog("Antes de entrar", width="large", dismissible=False)
def aviso_inicial():
    st.markdown(
        "Este sitio sirve para **consultar tweets que fueron archivados por la "
        "[Wayback Machine](https://web.archive.org/) y que no están disponibles en Twitter**. "
        "Son mensajes públicos de cuentas de diputados y diputadas. Algunos contienen "
        "lenguaje ofensivo o violento.\n\n"
        "- No está afiliado a X Corp. ni a Internet Archive.\n"
        "- Publicar un mensaje **no implica imputar ningún delito**: rige la presunción de inocencia.\n"
        "- Los mensajes se muestran tal cual, sin etiquetas ni valoraciones. La fuente verificable es siempre la captura archivada."
    )
    with st.expander("Leer el aviso legal completo"):
        st.markdown(AVISO_LEGAL)
    if st.button("He leído el aviso y quiero continuar", type="primary", width="stretch"):
        st.session_state.aviso_ok = True
        st.rerun()


if not st.session_state.get("aviso_ok"):
    aviso_inicial()
    st.stop()  # no se calcula ni se muestra nada hasta aceptar el aviso

df = load()
info = df.drop_duplicates("handle").set_index("handle")["nombre"].to_dict()
cuentas = sorted(info, key=lambda h: norm(info[h] or h))

# ---------------------------------------------------------------- barra lateral
with st.sidebar:
    st.header("Filtros")
    q = st.text_input("Buscar", placeholder="Texto, @usuario, nombre o ID", max_chars=150, help="No distingue mayúsculas ni tildes. Varias palabras: deben aparecer todas. Entre comillas: frase exacta.")
    sel = st.multiselect("Cuentas", cuentas, format_func=lambda h: label(h, info), placeholder="Todas las cuentas")

    anios = sorted(df["anio"].unique(), key=lambda a: (a == SIN_FECHA, a))
    sel_anios = st.pills(
        "Año", anios, selection_mode="multi", key="anios", help="Categoría por año de publicación. Sin selección: todos los años."
    )

    c1, c2 = st.columns(2)
    inc_rt = c1.toggle("Incluir RT", value=False, help="Por defecto solo se ven los mensajes propios.")
    inc_vacios = c2.toggle("Sin texto", value=False, help="Incluye capturas cuyo texto no se pudo recuperar.")

    fechas = df["fecha"].dropna()
    fmin, fmax = fechas.min().date(), fechas.max().date()
    rango = st.date_input("Fechas de publicación", (fmin, fmax), min_value=fmin, max_value=fmax, format="DD/MM/YYYY")

    orden = st.radio("Orden", ["Más recientes", "Más antiguos", "Por cuenta"], horizontal=True)
    ver_imgs = st.toggle("Mostrar imágenes", value=True, help="Se cargan desde los servidores de la red social.")

# ---------------------------------------------------------------- filtrado
m = pd.Series(True, index=df.index)
if sel:
    m &= df["handle"].isin(sel)
if sel_anios:
    m &= df["anio"].isin(sel_anios)
if not inc_rt:
    m &= ~df["es_rt"]
if not inc_vacios:
    m &= ~df["sin_texto"]
if isinstance(rango, tuple) and len(rango) == 2:
    d0, d1 = pd.Timestamp(rango[0]), pd.Timestamp(rango[1]) + pd.Timedelta(days=1)
    if (rango[0], rango[1]) != (fmin, fmax):
        m &= df["fecha"].between(d0, d1, inclusive="left")

terms = []
if q.strip():
    frases = re.findall(r'"([^"]+)"', q)
    resto = re.sub(r'"[^"]+"', " ", q)
    terms = [norm(t) for t in frases] + [norm(t) for t in resto.split()]
    terms = [t.lstrip("@") if t.startswith("@") else t for t in terms if t][:10]
    for t in terms:
        m &= df["_busca"].str.contains(t, regex=False)

res = df[m]
if orden == "Más recientes":
    res = res.sort_values(["fecha", "_orden"], ascending=False, na_position="last")
elif orden == "Más antiguos":
    res = res.sort_values(["fecha", "_orden"], na_position="last")
else:
    rank = {h: i for i, h in enumerate(cuentas)}
    res = res.assign(_c=res["handle"].map(rank)).sort_values(["_c", "fecha"])

# ---------------------------------------------------------------- cabecera
st.markdown(
    f'<div class="tf-brand"><div class="tf-logo">↺</div><h1>{TITLE}</h1></div>'
    '<p class="tf-sub">Consulta tweets de diputados y diputadas de Vox que fueron archivados por la '
    f'<a href="{WAYBACK}" target="_blank" rel="noopener noreferrer">Wayback Machine</a> '
    "y que ya no están disponibles en Twitter.</p>",
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="tf-notice">Sitio independiente, sin relación con X Corp. ni con Internet Archive. '
    "Publicar un mensaje no implica imputar delito alguno. La fuente verificable es la captura "
    "archivada enlazada en cada tuit. Consulta el <b>Aviso legal</b> en la pestaña correspondiente.</div>",
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Tuits que cumplen los filtros", f"{len(res):,}".replace(",", "."))
k2.metric("Cuentas", res["handle"].nunique())
k3.metric("Propios", f"{int((~res['es_rt']).sum()):,}".replace(",", "."))
k4.metric("Retuits", f"{int(res['es_rt'].sum()):,}".replace(",", "."))

tab_tuits, tab_anio, tab_resumen, tab_metodo, tab_legal = st.tabs(
    ["Tuits", "Por año", "Resumen por cuenta", "Cómo se hizo", "Aviso legal"]
)


# ---------------------------------------------------------------- tarjetas
def highlight(text: str, terms) -> str:
    out = html.escape(text)
    if not terms:
        return out
    # Resalta sin tener en cuenta tildes: se busca sobre el texto original normalizado (no sobre
    # el escapado, para no partir entidades como &amp;) y se escapa cada trozo por separado
    plain = norm(text)
    if len(plain) != len(text):
        return out
    spans = []
    for t in set(terms):
        for mt in re.finditer(re.escape(t), plain):
            spans.append((mt.start(), mt.end()))
    if not spans:
        return out
    spans.sort()
    merged = [list(spans[0])]
    for a, b in spans[1:]:
        if a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    pieces, cur = [], 0
    for a, b in merged:
        pieces += [html.escape(text[cur:a]), "<mark>", html.escape(text[a:b]), "</mark>"]
        cur = b
    pieces.append(html.escape(text[cur:]))
    return "".join(pieces)


def card(r) -> str:
    inicial = html.escape((r.nombre or r.handle or "?")[:1].upper())
    av = safe_url(r.avatar_url.replace("_normal.", "_bigger.") if r.avatar_url else "")
    # La inicial queda debajo: si la imagen ya no existe, se ve la inicial
    av_img = f'<i style="background-image:url(\'{html.escape(av, quote=True)}\')"></i>' if av and ver_imgs else ""
    fecha = r.fecha.strftime("%d/%m/%Y · %H:%M") if pd.notna(r.fecha) else "fecha desconocida"
    badges = '<span class="tf-b tf-del">BORRADO</span>'
    if r.es_rt:
        badges += '<span class="tf-b tf-rt">RT</span>'

    if r.sin_texto:
        cuerpo = '<div class="tf-text tf-missing">El texto no se pudo recuperar. Consulta la captura archivada.</div>'
    else:
        cuerpo = f'<div class="tf-text">{highlight(r.texto, terms).replace(chr(10), "<br>")}</div>'
    reply = f'<div class="tf-reply">{html.escape(r.respuesta_a.replace("Replying to", "En respuesta a"))}</div>' if r.respuesta_a else ""

    media = ""
    imgs = [u for u in (safe_url(x) for x in (r.imagenes if r.imagenes is not None else [])) if u]
    if imgs and ver_imgs:
        cls = "tf-media one" if len(imgs) == 1 else "tf-media"
        media = f'<div class="{cls}">' + "".join(
            f'<a href="{html.escape(u, quote=True)}" target="_blank" rel="noopener noreferrer"><img src="{html.escape(u, quote=True)}" referrerpolicy="no-referrer" alt="Imagen adjunta (puede no estar disponible)" loading="lazy"></a>'
            for u in imgs[:4]
        ) + "</div>"

    archivado = r.archive_fecha.strftime("%d/%m/%Y") if pd.notna(r.archive_fecha) else ""
    arch = safe_url(r.archive_url)
    enlace = f'<a href="{html.escape(arch, quote=True)}" target="_blank" rel="noopener noreferrer">Ver captura en Wayback ↗</a>' if arch else ""
    foot = (
        f'<div class="tf-foot">{enlace}'
        + (f"<span>Archivado el {archivado}</span>" if archivado else "")
        + f"<span>ID {html.escape(r.id)}</span></div>"
    )
    return (
        f'<div class="tf-card"><div class="tf-av">{inicial}{av_img}</div><div>'
        f'<div class="tf-head"><span class="tf-name">{html.escape(r.nombre)}</span>'
        f'<span class="tf-meta">@{html.escape(r.handle)} · {fecha}</span>'
        f'<span class="tf-badges">{badges}</span></div>'
        f"{reply}{cuerpo}{media}{foot}</div></div>"
    )


with tab_tuits:
    total = len(res)
    if not total:
        st.info("Ningún tuit cumple los filtros. Prueba a quitar alguno o a activar «Incluir RT».")
    else:
        paginas = math.ceil(total / PAGE_SIZE)
        top = st.columns([1, 1, 2])
        pag = top[0].number_input("Página", min_value=1, max_value=paginas, value=1, step=1)
        top[1].markdown(f"<div style='padding-top:2.1rem;color:var(--tf-muted)'>de {paginas}</div>", unsafe_allow_html=True)
        def csv_filtrado(sub=res):
            # Se genera solo al pulsar (antes se creaba un CSV de hasta 12 MB en cada rerun de
            # cada sesión y se guardaba en memoria del servidor)
            exp = sub.drop(columns=["_busca", "_orden", "sin_texto"] + (["_c"] if "_c" in sub else [])).copy()
            exp["imagenes"] = exp["imagenes"].map(" | ".join)
            return exp.to_csv(index=False).encode("utf-8-sig")

        top[2].download_button(
            f"Descargar los {total:,} tuits filtrados (CSV)".replace(",", "."),
            csv_filtrado,
            on_click="ignore",
            file_name="tuits_recuperados_wayback.csv",
            mime="text/csv",
            width="stretch",
        )
        trozo = res.iloc[(pag - 1) * PAGE_SIZE : pag * PAGE_SIZE]
        # st.markdown (no st.html) para conservar target="_blank" y los estilos en línea
        st.markdown('<div class="tf-feed">' + "".join(card(r) for r in trozo.itertuples()) + "</div>", unsafe_allow_html=True)
        st.caption(f"Mostrando {(pag - 1) * PAGE_SIZE + 1}–{min(pag * PAGE_SIZE, total)} de {total}. Cambia de página arriba.")

with tab_anio:
    if res.empty:
        st.info("Ningún tuit cumple los filtros.")
    else:
        ga = res.groupby("anio")["es_rt"]
        por_anio = pd.DataFrame({"Propios": ga.apply(lambda s: int((~s).sum())), "RT": ga.sum().astype(int)})
        por_anio = por_anio.loc[sorted(por_anio.index, key=lambda a: (a == SIN_FECHA, a))]
        st.caption("Tuits por año de publicación, calculado sobre los filtros actuales. Usa «Año» en la barra lateral para filtrar.")
        st.bar_chart(por_anio.drop(index=SIN_FECHA, errors="ignore"), stack=True, height=320)
        st.dataframe(
            por_anio.assign(Total=por_anio.sum(axis=1)).rename_axis("Año").reset_index(),
            hide_index=True,
            width="stretch",
        )

with tab_resumen:
    g = res.groupby("handle")
    tabla = pd.DataFrame(
        {
            "Diputado/a": [info[h] for h in g.size().index],
            "Cuenta": ["@" + h for h in g.size().index],
            "Propios": g["es_rt"].apply(lambda s: int((~s).sum())).values,
            "RT": g["es_rt"].sum().astype(int).values,
        }
    ).sort_values(["Propios", "RT"], ascending=False)
    st.caption("Calculado sobre los tuits que cumplen los filtros actuales.")
    st.dataframe(tabla, hide_index=True, width="stretch", height=min(38 * (len(tabla) + 1), 900))

with tab_metodo:
    st.markdown(
        f"""
- **Cuentas:** {df['handle'].nunique()} cuentas de diputados y diputadas de Vox en X.
- **Recuperación:** se consultó el índice de la Wayback Machine de Internet Archive y se
  comprobó, para cada mensaje archivado, si seguía publicado. Aquí solo aparecen los
  **{len(df):,} mensajes borrados** ({int((~df['es_rt']).sum()):,} propios y
  {int(df['es_rt'].sum()):,} retuits).""".replace(",", ".")
        + """
- **Fecha:** se deduce del identificador del mensaje (los IDs de X codifican el momento de
  publicación). En algunos mensajes muy antiguos no es posible y figura como desconocida.
- **Texto:** el de la captura archivada. Si no se pudo leer, el mensaje solo se muestra con
  «Sin texto» activado.
- **Sin valoraciones:** los mensajes aparecen tal cual, sin etiquetas ni clasificaciones
  temáticas. La única categoría es el año de publicación.
- **Verificación:** cada tarjeta enlaza a su captura en la [Wayback Machine](https://web.archive.org/). Esa es la fuente.
"""
    )

with tab_legal:
    st.markdown(AVISO_LEGAL)

st.markdown(
    '<div class="tf-footer">Proyecto periodístico independiente para consultar tweets archivados por la '
    f'<a href="{WAYBACK}" target="_blank" rel="noopener noreferrer">Wayback Machine</a> de Internet Archive '
    "que ya no están disponibles en Twitter. "
    "X y Twitter son marcas de X Corp.; este sitio no está afiliado a X Corp. ni a Internet Archive. "
    "Publicar un mensaje no implica imputar delito alguno.</div>",
    unsafe_allow_html=True,
)
