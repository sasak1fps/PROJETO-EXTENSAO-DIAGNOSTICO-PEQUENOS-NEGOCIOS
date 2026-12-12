import os
import re
import unicodedata
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# Trabalha sempre na pasta onde este script está, não importa de onde foi executado
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ------------------------- CONFIGURAÇÃO -------------------------
ARQ_FORMS = "respostas_forms.csv"
ARQ_OSM = "negocios_osm_rio_comprido.csv"
COL_SETOR = "Setor de Atuação"
COL_PAGAMENTO = "Meios de Pagamento Aceitos"
COL_CANAIS = "Canais Digitais Utilizados"
COL_VENDAS = "Vendas por Aplicativo / E-commerce"
COL_DESAFIO = "Principal Desafio"
# ----------------------------------------------------------------


def norm(txt) -> str:
    txt = "" if pd.isna(txt) else str(txt)
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", txt).strip().lower()


def achar_coluna(df: pd.DataFrame, alvo: str):
    alvo_n = norm(alvo)
    for col in df.columns:
        if alvo_n in norm(col):
            return col
    return None


def tem_pix(valor) -> int:
    return int("pix" in norm(valor))


def tem_rede_ou_whatsapp(valor) -> int:
    txt = norm(valor)
    if not txt or txt.startswith("nao utiliza"):
        return 0
    partes = [p.strip() for p in txt.split(";")]
    alvos = {"instagram", "facebook", "whatsapp business / grupos de clientes"}
    return int(any(p in alvos for p in partes))


def tem_google_maps(valor) -> int:
    return int("google meu negocio" in norm(valor) or "google maps" in norm(valor))


def tem_delivery_ecommerce(valor) -> int:
    return int(norm(valor).startswith("sim"))


def main():
    forms = pd.read_csv(ARQ_FORMS)
    print(f"{len(forms)} respostas lidas.\n")

    col_setor = achar_coluna(forms, COL_SETOR)
    col_pag = achar_coluna(forms, COL_PAGAMENTO)
    col_canais = achar_coluna(forms, COL_CANAIS)
    col_vendas = achar_coluna(forms, COL_VENDAS)
    col_desafio = achar_coluna(forms, COL_DESAFIO)

    faltando = [
        nome for nome, col in [
            (COL_SETOR, col_setor),
            (COL_PAGAMENTO, col_pag),
            (COL_CANAIS, col_canais),
            (COL_VENDAS, col_vendas),
        ]
        if col is None
    ]
    if faltando:
        raise SystemExit(f"Colunas não encontradas em '{ARQ_FORMS}': {faltando}")

    d1 = "Pagamento digital (Pix)"
    d2 = "Redes sociais / WhatsApp"
    d3 = "Google Meu Negócio / Maps"
    d4 = "Delivery / E-commerce"
    nomes_dim = [d1, d2, d3, d4]

    forms[d1] = forms[col_pag].apply(tem_pix)
    forms[d2] = forms[col_canais].apply(tem_rede_ou_whatsapp)
    forms[d3] = forms[col_canais].apply(tem_google_maps)
    forms[d4] = forms[col_vendas].apply(tem_delivery_ecommerce)

    forms["indice"] = forms[nomes_dim].sum(axis=1)
    forms["nivel"] = pd.cut(
        forms["indice"],
        bins=[-1, 1, 2, 4],
        labels=["Baixo (0-1)", "Médio (2)", "Alto (3-4)"],
    )
    forms["categoria"] = forms[col_setor].fillna("Não informado")
    forms["principal_desafio"] = forms[col_desafio].fillna("Não informado") if col_desafio else ""

    print("% de negócios que atendem cada dimensão:")
    pct = (forms[nomes_dim].mean() * 100).round(1)
    print(pct.to_string())

    print(f"\nÍndice médio: {forms['indice'].mean():.2f} / {len(nomes_dim)}")
    print("\nDistribuição por nível:")
    print(forms["nivel"].value_counts().sort_index().to_string())

    print("\nÍndice médio por setor:")
    print(forms.groupby("categoria")["indice"].agg(["count", "mean"]).round(2).to_string())

    if Path(ARQ_OSM).exists():
        osm = pd.read_csv(ARQ_OSM)
        print(f"\nBase OSM '{ARQ_OSM}' disponível com {len(osm)} estabelecimentos.")

    # Saídas
    colunas_internas = ["categoria", "principal_desafio", *nomes_dim, "indice", "nivel"]
    forms[colunas_internas].to_csv("resultado_indice.csv", index=False, encoding="utf-8-sig")

    anon = forms[["categoria", "principal_desafio", *nomes_dim, "indice", "nivel"]].copy()
    anon.insert(0, "id", [f"N{i+1:02d}" for i in range(len(anon))])
    anon.to_csv("resultado_indice_anonimo.csv", index=False, encoding="utf-8-sig")

    # Gráficos
    ax = pct.sort_values().plot(kind="barh", figsize=(8, 4), color="#2a6fb0")
    ax.set_xlabel("% dos negócios da amostra")
    ax.set_title(f"Adoção digital por dimensão (n={len(forms)})")
    ax.set_xlim(0, 105)
    plt.tight_layout()
    plt.savefig("grafico_dimensoes.png", dpi=150)
    plt.close()

    ax = (
        forms["nivel"]
        .value_counts()
        .reindex(["Baixo (0-1)", "Médio (2)", "Alto (3-4)"])
        .fillna(0)
        .astype(int)
        .plot(kind="bar", figsize=(6, 4), color="#e0893a", rot=0)
    )
    ax.set_ylabel("Nº de negócios")
    ax.set_title("Nível de maturidade digital (escala 0–4)")
    plt.tight_layout()
    plt.savefig("grafico_niveis.png", dpi=150)
    plt.close()

    print("\nArquivos gerados: resultado_indice.csv, resultado_indice_anonimo.csv, "
          "grafico_dimensoes.png, grafico_niveis.png")


if __name__ == "__main__":
    main()