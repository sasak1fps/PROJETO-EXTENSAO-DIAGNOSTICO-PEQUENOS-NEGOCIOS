# PROJETO-EXTENSAO-DIAGNOSTICO-PEQUENOS-NEGOCIOS
# Diagnóstico Socioeconômico e de Maturidade Digital de Pequenos Negócios — Rio Comprido (RJ)

Projeto de Extensão em Ciência de Dados — Curso de Ciência da Computação  
**Instituição:** Centro Universitário Carioca (UniCarioca)  
**Orientação:** Profª. Ana Carolina Carius  

## Visão Geral
Este projeto investiga a presença digital e os principais desafios de pequenos negócios no entorno do campus da UniCarioca, no bairro do **Rio Comprido (RJ)**, combinando:
- **Coleta geoespacial pública (OpenStreetMap / Overpass API):** 134 estabelecimentos levantados em um raio de 1.200 m ao redor das coordenadas aproximadas `-22.9235, -43.2150`.
- **Pesquisa primária com empreendedores (Google Forms):** 50 respostas válidas mediante aceite de Termo de Consentimento Livre e Esclarecido (TCLE) e anonimização em conformidade com a LGPD.

## Principais Resultados da Amostra (n = 50)
- **Índice de Maturidade Digital (escala de 0 a 4):** média de **3,08 / 4,00** (82,0% no nível *Alto [3–4]*, 18,0% no nível *Médio [2]* e 0% no nível *Baixo [0–1]*).
- **Adoção por dimensão:**
  - Pagamento digital (Pix): **100,0%**
  - Redes sociais / WhatsApp Business: **82,0%**
  - Delivery / E-commerce: **80,0%**
  - Google Meu Negócio / Maps: **46,0%** (principal oportunidade de melhoria identificada)
- **Principais desafios relatados:** Segurança pública / Infraestrutura da região (14), Custos operacionais e impostos (13), Atrair novos clientes / Divulgação (9), Concorrência com grandes redes ou e-commerce (8) e Falta de mão de obra qualificada (6).

## Estrutura dos Arquivos
- `levantar_negocios_osm.py`: consulta a Overpass API (com *retry/backoff* e cache JSON local) e gera `negocios_osm_rio_comprido.csv`.
- `indice_maturidade_digital.py`: processa `respostas_forms.csv`, calcula o índice (0–4), gera `resultado_indice.csv`, `resultado_indice_anonimo.csv` (`N01` a `N50`) e salva os gráficos `grafico_dimensoes.png` e `grafico_niveis.png`.
- `dashboard_streamlit.py`: painel interativo em Streamlit com filtros, indicadores, gráficos e mapa dos estabelecimentos do OSM.
- `negocios_osm_rio_comprido.csv`: base georreferenciada tratada do OpenStreetMap (134 registros).
- `resultado_indice_anonimo.csv`: base consolidada e anonimizada (LGPD) utilizada no painel.
- `grafico_dimensoes.png` e `grafico_niveis.png`: gráficos estáticos gerados para o relatório e apresentação.

## Como Executar Localmente
1. Instale as dependências em Python 3.x:
   ```bash
   pip install pandas requests matplotlib streamlit
2.Para atualizar os dados do OpenStreetMap (opcional, pois o CSV já está incluído):

Bash
python levantar_negocios_osm.py

3.Para recalcular o índice e gerar os gráficos (se necessário):

Bash
python indice_maturidade_digital.py

4.Para abrir o dashboard interativo:

Bash
streamlit run dashboard_streamlit.py

5.Privacidade e Limitações (LGPD)
Dados de identificação pessoal não são publicados na base analítica (resultado_indice_anonimo.csv utiliza códigos N01 a N50).

A pesquisa primária corresponde a uma amostra por conveniência de 50 estabelecimentos, e a base do OSM possui cobertura colaborativa parcial e inclui bordas de bairros vizinhos no raio de 1.200 m.
