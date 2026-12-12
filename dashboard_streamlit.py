import os
from pathlib import Path

import pandas as pd
import streamlit as st

# Trabalha sempre na pasta onde este script está, não importa de onde foi executado
os.chdir(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="Maturidade Digital - Rio Comprido",
    page_icon="📊",
    layout="wide",
)

ARQ_INDICE = "resultado_indice_anonimo.csv"
ARQ_OSM = "negocios_osm_rio_comprido.csv"
ORDEM_NIVEIS = ["Baixo (0-1)", "Médio (2)", "Alto (3-4)"]
COLUNAS_FIXAS = {"id", "categoria", "indice", "nivel", "principal_desafio"}


@st.cache_data
def ler(origem):
    return pd.read_csv(origem)


# ---------------------------- Barra lateral ----------------------------
st.sidebar.header("Dados")
up_indice = st.sidebar.file_uploader("CSV do índice (anonimizado)", type="csv")
up_osm = st.sidebar.file_uploader("CSV do OpenStreetMap (opcional)", type="csv")

origem_indice = up_indice or (ARQ_INDICE if Path(ARQ_INDICE).exists() else None)
origem_osm = up_osm or (ARQ_OSM if Path(ARQ_OSM).exists() else None)

st.title("📊 Maturidade Digital dos Pequenos Negócios")
st.caption(
    "Entorno da UniCarioca · Rio Comprido, Rio de Janeiro · "
    "Projeto de Extensão em Ciência de Dados"
)

if origem_indice is None:
    st.info(
        "Envie o CSV do índice na barra lateral ou coloque "
        f"`{ARQ_INDICE}` na mesma pasta deste arquivo."
    )
    st.stop()

df = ler(origem_indice)
dims = [c for c in df.columns if c not in COLUNAS_FIXAS]

if not dims or "indice" not in df.columns or "nivel" not in df.columns:
    st.error(
        "O arquivo CSV selecionado não possui as colunas esperadas "
        "(`indice`, `nivel` e colunas de dimensões)."
    )
    st.stop()

st.sidebar.header("Filtros")
cats = sorted(df["categoria"].dropna().unique())
sel_cats = st.sidebar.multiselect("Tipo de negócio", cats, default=cats)
niveis = [n for n in ORDEM_NIVEIS if n in set(df["nivel"].dropna())]
sel_niveis = st.sidebar.multiselect("Nível de maturidade", niveis, default=niveis)

dff = df[df["categoria"].isin(sel_cats) & df["nivel"].isin(sel_niveis)]
if dff.empty:
    st.warning("Nenhum negócio com esses filtros.")
    st.stop()

# ------------------------------- Indicadores ---------------------------
escala_max = len(dims)
pct = (dff[dims].mean() * 100).round(1)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Negócios na amostra", len(dff))
c2.metric("Índice médio", f"{dff['indice'].mean():.2f} / {escala_max}")
c3.metric("Dimensão mais adotada", pct.idxmax().split(" (")[0], f"{pct.max():.0f}%")
c4.metric("Dimensão menos adotada", pct.idxmin().split(" (")[0], f"{pct.min():.0f}%")

# -------------------------------- Gráficos -----------------------------
esq, dir_ = st.columns(2)
with esq:
    st.subheader("% de negócios por dimensão digital")
    st.bar_chart(pct, y_label="% dos negócios")
with dir_:
    st.subheader("Distribuição por nível")
    contagem = (
        dff["nivel"]
        .value_counts()
        .reindex(ORDEM_NIVEIS)
        .fillna(0)
        .astype(int)
    )
    st.bar_chart(contagem, y_label="Nº de negócios")

st.subheader("Índice médio por tipo de negócio")
por_cat = (
    dff.groupby("categoria")["indice"]
    .agg(negocios="count", indice_medio="mean")
    .round(2)
    .sort_values("indice_medio", ascending=False)
)
st.dataframe(por_cat, width="stretch")
if (por_cat["negocios"] < 5).any():
    st.caption("⚠️ Categorias com menos de 5 negócios: interpretar com cautela.")

if "principal_desafio" in dff.columns:
    st.subheader("Principais desafios relatados")
    desafios = (
        dff["principal_desafio"]
        .fillna("Não informado")
        .value_counts()
        .sort_values(ascending=True)
    )
    st.bar_chart(desafios, horizontal=True, x_label="Nº de respostas")

# ---------------------------------- Mapa -------------------------------
st.subheader("Mapa dos estabelecimentos levantados (OpenStreetMap)")
if origem_osm is None:
    st.info(f"Para ver o mapa, envie `{ARQ_OSM}` na barra lateral.")
else:
    osm = ler(origem_osm).dropna(subset=["lat", "lon"])
    tipos = sorted(osm["categoria_osm"].dropna().unique())
    sel_tipos = st.multiselect("Categoria no mapa", tipos, default=tipos)
    osm_f = osm[osm["categoria_osm"].isin(sel_tipos)]

    m1, m2 = st.columns([3, 1])
    with m1:
        st.map(osm_f[["lat", "lon"]], size=20)
    with m2:
        colunas_digitais = [c for c in ("site", "instagram", "facebook") if c in osm_f]
        if colunas_digitais and len(osm_f):
            tem = osm_f[colunas_digitais].fillna("").ne("").any(axis=1).mean() * 100
            st.metric("Estabelecimentos no mapa", len(osm_f))
            st.metric("Com site/rede social no OSM", f"{tem:.0f}%")
            st.caption(
                "O OSM não cobre tudo; este número tende a subestimar a presença digital real."
            )

# ---------------------------------- Rodapé -----------------------------
with st.expander("Notas metodológicas"):
    st.markdown(
        "- **Amostra por conveniência**: os resultados descrevem os negócios entrevistados e "
        "não representam todo o bairro.\n"
        f"- **Índice (0 a {escala_max})**: 1 ponto por dimensão avaliada a partir das respostas "
        "do formulário, com pesos iguais.\n"
        "- **Privacidade (LGPD)**: os dados exibidos são anonimizados; nomes e CNPJs não são publicados.\n"
        "- **Mapa**: estabelecimentos levantados no OpenStreetMap, independentes das respostas do formulário."
    )