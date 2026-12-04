"""Avalia H2 no teste de 2025, preservando o pareamento por resultado e por compra.

Saídas em dados/: validacao_h2.csv, validacao_h2_por_material.csv e
validacao_h2_metodo.json. Execute com: python src/avaliar_h2.py.
"""
import csv
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path

import numpy as np


DADOS = Path(__file__).resolve().parents[1] / "dados"
ITEM_EXTREMO = "4567930590040202500011"
FORNECEDOR_EXTREMO = "F-942364838e099c7b"
SEMENTE = 20261204
PERMUTACOES = 19999


def numero(valor):
    return Decimal(valor.replace(",", "."))


def ler_teste():
    with (DADOS / "triagem_2025.csv").open(encoding="utf-8-sig", newline="") as fonte:
        registros = [r for r in csv.DictReader(fonte, delimiter=";") if r["valida_teste"] == "1"]
    for r in registros:
        for campo, previsao in (("erro_baseline", "baseline"), ("erro_modelo", "referencia")):
            r[campo] = numero(r[campo])
            if r[campo] != abs(numero(r["preco_unitario"]) - numero(r[previsao])):
                raise ValueError(f"Erro de previsão inconsistente no item {r['id_compra_item']}")
        if not r["id_compra"]:
            raise ValueError("Resultado sem identificador de compra no teste temporal")
    return registros


def erros_inteiros(grupo):
    # A mediana de inteiros ou semi-inteiros permite comparar empates sem tolerância arbitrária.
    pares = [(r["erro_baseline"], r["erro_modelo"]) for r in grupo]
    casas = max(0, max(-v.normalize().as_tuple().exponent for par in pares for v in par))
    escala = 10 ** casas
    erros = np.array([(int(b * escala), int(m * escala)) for b, m in pares], dtype=np.int64)
    return erros[:, 0], erros[:, 1], escala


def comparar(grupo, testar=False):
    referencia, modelo, escala = erros_inteiros(grupo)
    compras, indices = np.unique([r["id_compra"] for r in grupo], return_inverse=True)
    mediana_ref, mediana_vol = np.median(referencia), np.median(modelo)
    diferenca = mediana_ref - mediana_vol
    mae_ref, mae_vol = np.mean(referencia), np.mean(modelo)
    resultado = {
        "resultados": len(grupo), "compras": len(compras),
        "medae_referencia": float(mediana_ref / escala), "medae_volume": float(mediana_vol / escala),
        "ganho_medae": float(diferenca / escala), "mae_referencia": float(mae_ref / escala),
        "mae_volume": float(mae_vol / escala), "ganho_mae": float((mae_ref - mae_vol) / escala),
    }
    if testar:
        gerador = np.random.default_rng(SEMENTE)
        extremos = 0
        for inicio in range(0, PERMUTACOES, 100):
            tamanho = min(100, PERMUTACOES - inicio)
            por_compra = gerador.integers(0, 2, size=(tamanho, len(compras)), dtype=np.uint8)
            trocar = por_compra[:, indices].astype(bool)
            ref_simulada = np.median(np.where(trocar, modelo, referencia), axis=1)
            vol_simulada = np.median(np.where(trocar, referencia, modelo), axis=1)
            extremos += np.count_nonzero(np.abs(ref_simulada - vol_simulada) >= abs(diferenca))
        resultado["permutacoes"] = PERMUTACOES
        resultado["extremos_bilaterais"] = int(extremos)
        resultado["p_bilateral"] = (int(extremos) + 1) / (PERMUTACOES + 1)
    return resultado


def salvar_tabela(nome, linhas):
    with (DADOS / nome).open("w", encoding="utf-8-sig", newline="") as destino:
        escritor = csv.DictWriter(destino, list(linhas[0]), delimiter=";", lineterminator="\n")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({k: format(v, ".10g").replace(".", ",") if isinstance(v, float) else v
                               for k, v in linha.items()})


def main():
    registros = ler_teste()
    extremos = [r for r in registros if (r["id_compra_item"], r["fornecedor"])
                == (ITEM_EXTREMO, FORNECEDOR_EXTREMO)]
    if len(extremos) != 1:
        raise ValueError("O teste precisa conter uma linha para o registro da análise de sensibilidade")
    extremo = extremos[0]
    if extremo["erro_modelo"] != max(r["erro_modelo"] for r in registros):
        raise ValueError("O registro especificado deixou de ser o maior erro do modelo")
    sem_extremo = [r for r in registros if r is not extremo]
    cenarios = [
        {"cenario": rotulo, **comparar(grupo, testar=True)}
        for rotulo, grupo in (("Teste integral", registros), ("Sem o registro extremo", sem_extremo))
    ]
    por_material = defaultdict(list)
    for r in registros:
        por_material[(r["catmat"], r["material"])].append(r)
    materiais = [
        {"catmat": catmat, "material": material, **comparar(grupo)}
        for (catmat, material), grupo in sorted(por_material.items(), key=lambda x: x[0][1])
    ]
    salvar_tabela("validacao_h2.csv", cenarios)
    salvar_tabela("validacao_h2_por_material.csv", materiais)

    metadados = {
        "fonte": "dados/triagem_2025.csv; valida_teste = 1; ajuste em 2024; teste em 2025",
        "unidade": "R$ por unidade de fornecimento declarada; cada resultado de item/fornecedor tem peso um",
        "ganho": "erro da referência por apresentação menos erro do modelo por faixa de quantidade",
        "estatistica": "diferença entre as medianas dos erros absolutos dos dois métodos",
        "teste": "permutação Monte Carlo bilateral; em cada réplica, troca ou mantém os rótulos de "
                 "todos os pares de erros de cada id_compra com igual probabilidade e calcula a estatística",
        "hipotese_nula": "permutabilidade dos rótulos dos dois métodos dentro de cada compra; "
                        "compras permutadas independentemente",
        "p_bilateral": "(1 + réplicas com módulo da estatística ao menos igual ao observado) / (1 + réplicas)",
        "limites": "inferência condicional às compras e aos materiais observados; compras do mesmo órgão "
                   "podem compartilhar preços ou fornecedores. Descrições por material não receberam testes individuais.",
        "permutacoes": PERMUTACOES, "semente": SEMENTE,
        "extremo": {
            "id_compra_item": ITEM_EXTREMO, "fornecedor": FORNECEDOR_EXTREMO,
            "id_compra": extremo["id_compra"], "material": extremo["material"], "orgao": extremo["orgao"],
            "preco_unitario": str(numero(extremo["preco_unitario"])),
            "url_fonte": extremo["url_fonte"],
            "fracao_erro_absoluto_modelo_pct": float(100 * extremo["erro_modelo"] /
                                                     sum(r["erro_modelo"] for r in registros)),
            "tratamento": "preservado no teste integral; somente esta linha é retirada na análise de sensibilidade",
        },
    }
    (DADOS / "validacao_h2_metodo.json").write_text(
        json.dumps(metadados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for linha in cenarios:
        print(f"{linha['cenario']}: n={linha['resultados']}, "
              f"ganho MedAE={linha['ganho_medae']:.4f}, p bilateral={linha['p_bilateral']:.5f}")


if __name__ == "__main__":
    main()
