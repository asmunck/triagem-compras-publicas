"""Sensibilidade do sinal R1 ao IPCA nacional no mês do resultado da compra.

R1 compara o preço com Q3 + 1,5 × (Q3 − Q1) da sua coorte em 2024.
Aqui, cada preço de 2024 e 2025 é expresso em reais de dezembro de 2024.
O IPCA de 2025 serve apenas para converter o preço observado daquele mês.
Esta simulação retrospectiva pressupõe a divulgação do índice do mês; o IPCA
geral do consumidor pode divergir dos preços de cada material comprado.

Execute python src/avaliar_ipca.py para reproduzir com a série congelada.
A opção --conferir-fonte compara os 24 valores ao serviço oficial do IBGE.
"""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
from urllib.request import urlopen

from triagem import coorte, csv_saida, quantil


RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
SERIE = DADOS / "ipca_2024_2025.csv"
URL_IBGE = "https://apisidra.ibge.gov.br/values/t/1737/n1/1/v/2266/p/202401-202512?formato=json"
MES_BASE = "2024-12"


def ler_csv(caminho):
    with caminho.open(encoding="utf-8-sig", newline="") as arq:
        return list(csv.DictReader(arq, delimiter=";"))


def decimal_br(valor):
    return Decimal(valor.replace(",", "."))


def ler_indices(conferir_fonte):
    linhas = ler_csv(SERIE)
    indices = {r["mes"]: decimal_br(r["numero_indice"]) for r in linhas}
    meses = {f"{ano}-{mes:02}" for ano in (2024, 2025) for mes in range(1, 13)}
    if len(linhas) != len(meses) or set(indices) != meses or min(indices.values()) <= 0:
        raise ValueError("Série de número-índices do IPCA incompleta ou inválida")
    if conferir_fonte:
        with urlopen(URL_IBGE, timeout=30) as resposta:
            sidra = json.load(resposta)[1:]  # A primeira linha descreve as colunas.
        online = {r["D3C"][:4] + "-" + r["D3C"][4:]: Decimal(r["V"]) for r in sidra
                  if r["D2C"] == "2266" and r["D1C"] == "1"}
        if online != indices:
            raise ValueError("Divergência entre IPCA congelado e SIDRA 1737/2266")
    return indices


def preco_constante(registro, indices):
    mes = registro["data_resultado"][:7]
    return decimal_br(registro["preco_unitario"]) * indices[MES_BASE] / indices[mes]


def calcular_cercas(treino, indices, minimo):
    grupos = defaultdict(list)
    for registro in treino:
        if registro["status"] == "Elegível":
            grupos[coorte(registro)].append(preco_constante(registro, indices))
    cercas = {}
    for chave, precos in grupos.items():
        if len(precos) >= minimo:
            q1, q3 = quantil(precos, 1, 4), quantil(precos, 3, 4)
            cercas[chave] = q3 + Decimal("1.5") * (q3 - q1)
    return cercas


def recalcular(teste, indices, cercas):
    resultados = []
    for r in teste:
        if r["status"] != "Comparável":
            continue
        preco = preco_constante(r, indices)
        limite = cercas[coorte(r)]
        r1_nominal = int(r["r1_preco"])
        r1_ipca = int(preco > limite)
        outros = int(r["r2_lote"]) or int(r["r3_recorrencia"])
        fila_nominal = int(r1_nominal or outros)
        if fila_nominal != int(bool(r["posicao"])):
            raise ValueError(f"Fila nominal divergente no item {r['id_compra_item']}")
        resultados.append({
            "material": r["material"], "apresentacao": r["apresentacao"],
            "id_compra_item": r["id_compra_item"], "fornecedor": r["fornecedor"],
            "data_resultado": r["data_resultado"], "r1_nominal": r1_nominal, "r1_ipca": r1_ipca,
            "fila_nominal": fila_nominal, "fila_ipca": int(r1_ipca or outros),
            "preco_nominal": decimal_br(r["preco_unitario"]),
            "limite_nominal": decimal_br(r["limite_superior"]),
            "preco_dez_2024": preco.quantize(Decimal("0.000001")),
            "limite_dez_2024": limite.quantize(Decimal("0.000001")),
        })
    return resultados


def resumir(rotulo, grupo):
    return {
        "recorte": rotulo, "comparaveis": len(grupo),
        "r1_nominal": sum(r["r1_nominal"] for r in grupo),
        "r1_ipca": sum(r["r1_ipca"] for r in grupo),
        "saem_de_r1": sum(r["r1_nominal"] > r["r1_ipca"] for r in grupo),
        "entram_em_r1": sum(r["r1_nominal"] < r["r1_ipca"] for r in grupo),
        "fila_nominal": sum(r["fila_nominal"] for r in grupo),
        "fila_ipca": sum(r["fila_ipca"] for r in grupo),
        "saem_da_fila": sum(r["fila_nominal"] > r["fila_ipca"] for r in grupo),
        "entram_na_fila": sum(r["fila_nominal"] < r["fila_ipca"] for r in grupo),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conferir-fonte", action="store_true", help="Consultar e comparar o SIDRA")
    indices = ler_indices(parser.parse_args().conferir_fonte)
    config = json.loads((RAIZ / "config" / "materiais.json").read_text(encoding="utf-8"))
    cercas = calcular_cercas(ler_csv(DADOS / "treino_2024.csv"), indices, config["historico_minimo"])
    resultados = recalcular(ler_csv(DADOS / "triagem_2025.csv"), indices, cercas)
    por_material = defaultdict(list)
    for r in resultados:
        por_material[r["material"]].append(r)
    total = resumir("Todos", resultados)
    resumo = [total] + [resumir(m, grupo) for m, grupo in sorted(por_material.items())]
    csv_saida(DADOS / "sensibilidade_r1_ipca.csv", resumo[0].keys(), resumo)
    mudancas = [r for r in resultados if r["r1_nominal"] != r["r1_ipca"]]
    csv_saida(DADOS / "mudancas_r1_ipca.csv", resultados[0].keys(), mudancas)
    print(f"{total['comparaveis']} resultados. R1 nominal {total['r1_nominal']}, "
          f"R1 IPCA {total['r1_ipca']}; fila nominal {total['fila_nominal']}, fila IPCA {total['fila_ipca']}.")


if __name__ == "__main__":
    main()
