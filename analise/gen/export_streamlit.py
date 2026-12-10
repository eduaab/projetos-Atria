"""Exporta uma versão compacta do modelo estrela para o app Streamlit (analise/streamlit/dados).

Rode depois de gen_tables.py. Só leva as colunas que o app usa, em CSV comprimido,
para o app abrir rápido sem precisar simular os dados de novo.
"""
import pandas as pd
from pathlib import Path

R = Path(__file__).resolve().parent.parent
C = R / "data/core"
OUT = R / "streamlit/dados"
OUT.mkdir(parents=True, exist_ok=True)

plat = pd.read_csv(C / "dim_plataforma.csv").set_index("plataforma_id").nome

ped = pd.read_csv(C / "fato_pedido.csv")
ped["canal"] = ped.plataforma_id.map(plat)
ped = ped[["pedido_id", "loja_id", "canal", "cliente_id", "data_pedido", "status", "valor_itens", "desconto_pct",
           "lucro_liquido", "data_envio", "atrasado", "categoria_principal", "evento", "qtd_itens"]]

conv = pd.read_csv(C / "fato_conversa.csv")
conv["origem_post"] = conv.origem_post_id.notna().astype(int)
conv = conv[["conversa_id", "loja_id", "canal", "iniciada_em", "hora", "dia_semana", "intencao", "cliente_recorrente",
             "valor_historico", "origem_post", "msgs_cliente", "enviou_midia", "tempo_primeira_resposta_min", "converteu_7d"]]

post = pd.read_csv(C / "fato_post_instagram.csv")[["post_id", "loja_id", "tipo", "publicado_em", "alcance", "curtidas",
                                                    "comentarios", "salvamentos", "compartilhamentos", "conversas_48h_atribuidas"]]
cli = pd.read_csv(C / "dim_cliente.csv")[["cliente_id", "loja_id", "omnichannel"]]
rec = pd.read_csv(C / "fato_reclamacao.csv")[["pedido_id"]].drop_duplicates()
loja = pd.read_csv(C / "dim_loja.csv")[["loja_id", "nome", "cidade", "uf", "data_adocao_atria", "grupo"]]

for nome, df in {"pedidos": ped, "conversas": conv, "posts": post, "clientes": cli, "reclamacoes": rec, "lojas": loja}.items():
    df.to_csv(OUT / f"{nome}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(nome, len(df), f"{(OUT / f'{nome}.csv.gz').stat().st_size / 1024:.0f} KB")
