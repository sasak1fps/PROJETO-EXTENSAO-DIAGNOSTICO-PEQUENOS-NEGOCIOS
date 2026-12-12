import json
import os
import time
import pandas as pd
import requests

# Trabalha sempre na pasta onde este script está
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ------------------------- CONFIGURAÇÃO -------------------------
# UniCarioca - Campus Rio Comprido: confirme no Google Maps se quiser precisão máxima
LAT, LON = -22.9235, -43.2150
RAIO_METROS = 1200
SAIDA_CSV = "negocios_osm_rio_comprido.csv"
CACHE_JSON = "cache_overpass_rio_comprido.json"
USAR_CACHE = True
# ----------------------------------------------------------------

ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

CONSULTA = f"""
[out:json][timeout:90];
(
  nwr["shop"]["name"](around:{RAIO_METROS},{LAT},{LON});
  nwr["craft"]["name"](around:{RAIO_METROS},{LAT},{LON});
  nwr["office"]["name"](around:{RAIO_METROS},{LAT},{LON});
  nwr["amenity"~"restaurant|cafe|fast_food|bar|pub|pharmacy|bank|dentist|doctors|clinic|veterinary|car_wash|fuel|ice_cream|bakery"]["name"](around:{RAIO_METROS},{LAT},{LON});
  nwr["healthcare"]["name"](around:{RAIO_METROS},{LAT},{LON});
);
out center tags;
"""


def buscar_com_cache():
    if USAR_CACHE and os.path.exists(CACHE_JSON):
        with open(CACHE_JSON, "r", encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, list) and len(dados) > 0:
            print(f"📂 Usando cache local '{CACHE_JSON}' ({len(dados)} elementos).")
            return dados

    headers = {
        "User-Agent": "Projeto-Extensao-UniCarioca-RioComprido/1.0 (contato: aluno@unicarioca.edu.br)"
    }

    # 2 rodadas pelos servidores com espera crescente (backoff)
    esperas = [5, 15, 30]
    for tentativa, espera in enumerate(esperas, start=1):
        for url in ENDPOINTS:
            try:
                print(f"🔄 Tentativa {tentativa} em {url}...")
                r = requests.post(
                    url,
                    data={"data": CONSULTA},
                    headers=headers,
                    timeout=120,
                )

                if r.status_code == 200:
                    try:
                        payload = r.json()
                    except ValueError as err:
                        print(f"⚠️ {url}: resposta não é JSON válido ({err}).")
                        continue

                    elementos = payload.get("elements", [])
                    with open(CACHE_JSON, "w", encoding="utf-8") as f:
                        json.dump(elementos, f, ensure_ascii=False, indent=2)
                    print(f"💾 Cache salvo em '{CACHE_JSON}' ({len(elementos)} elementos).")
                    return elementos

                print(f"⚠️ {url}: HTTP {r.status_code}")

            except requests.RequestException as e:
                print(f"❌ {url}: erro de rede ({e})")

        if tentativa < len(esperas):
            print(f"⏳ Aguardando {espera}s antes da próxima rodada...")
            time.sleep(espera)

    raise SystemExit(
        "Overpass indisponível após várias tentativas. "
        "Se já houver cache anterior, rode novamente ou tente em alguns minutos."
    )


def categoria(tags):
    for chave in ("shop", "amenity", "craft", "office", "healthcare"):
        if chave in tags:
            return f"{chave}={tags[chave]}"
    return ""


def main():
    elementos = buscar_com_cache()
    linhas = []

    for el in elementos:
        t = el.get("tags", {})
        center = el.get("center") or {}
        lat = el.get("lat") if el.get("lat") is not None else center.get("lat")
        lon = el.get("lon") if el.get("lon") is not None else center.get("lon")

        rua = t.get("addr:street", "")
        num = t.get("addr:housenumber", "")
        endereco = f"{rua}, {num}".strip(", ")

        linhas.append({
            "nome": t.get("name"),
            "categoria_osm": categoria(t),
            "endereco": endereco,
            "bairro": t.get("addr:suburb", ""),
            "telefone": t.get("phone") or t.get("contact:phone", ""),
            "site": t.get("website") or t.get("contact:website", ""),
            "instagram": t.get("contact:instagram", ""),
            "facebook": t.get("contact:facebook", ""),
            "lat": lat,
            "lon": lon,
            "cnpj": "",
            "fonte_cnpj": "",
        })

    df = pd.DataFrame(linhas).dropna(subset=["nome"])
    df = df.drop_duplicates(subset=["nome", "lat", "lon"])
    df.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")

    print(f"\n✅ {len(df)} estabelecimentos salvos em '{SAIDA_CSV}'.")
    if not df.empty:
        print("\nPor categoria:")
        print(df["categoria_osm"].value_counts().head(15))
        com_digital = (
            (df["site"].fillna("") != "")
            | (df["instagram"].fillna("") != "")
            | (df["facebook"].fillna("") != "")
        ).mean()
        print(
            f"\n% com site/rede social mapeada no OSM: {com_digital:.0%} "
            "(subestimado: o OSM não cobre tudo)"
        )


if __name__ == "__main__":
    main()