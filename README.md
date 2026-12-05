# Triagem de compras públicas

Quais compras merecem ser abertas primeiro por uma equipe de controle? O painel compara 2.426 resultados de 2025 com o histórico de 2024 para oito materiais do Compras.gov.br. Ao abrir uma ocorrência, é possível ver o preço declarado, a apresentação do material, o motivo da seleção e o processo de origem.

[Abrir painel](https://asmunck.github.io/triagem-compras-publicas/) · [Executar no Colab](https://colab.research.google.com/github/asmunck/triagem-compras-publicas/blob/v1.0.3/analise_compras.ipynb) · [Código e dados da entrega v1.0.3](https://github.com/asmunck/triagem-compras-publicas/tree/v1.0.3)

## Abrir o painel

Para consultar o painel offline, extraia o ZIP do projeto e abra `index.html` em um navegador. O arquivo também funciona sozinho, sem servidor ou conexão. As consultas à API oficial exigem internet.

1. Em **Fila de revisão**, combine família, material, UF, esfera e busca no objeto ou órgão. Abra uma linha para consultar a compra, a unidade, os sinais, o preço de referência e a origem. O CSV exporta toda a fila filtrada na ordenação escolhida.
2. Use **Abrir caso de paracetamol** para consultar o item 1603320600054202500043. A fonte informa a unidade “Comprimido” e descreve uma caixa com 20 comprimidos. A ficha distingue a comparação estatística da verificação documental.
3. Em **Cobertura**, veja quantos resultados têm referência e quantos dependem de identificação da apresentação ou de histórico adicional.
4. Em **Validação e previsão**, compare o modelo por faixa com a mediana de cada apresentação. Escolha um material e uma quantidade para simular um lote com todo o histórico de 2025. O cenário inicial usa 30 teclados USB.

Quando um item acumula sinais, ele sobe na fila. Na compra de água sanitária da posição 5, por exemplo, duas aquisições próximas envolviam destinos e quantidades diferentes. A ficha permite conferir ambas antes de interpretar a recorrência.

## Conferência dos alertas

As [28 fichas documentadas](casos/leitura_exploratoria.csv) reúnem o item, as fontes, o trecho consultado e a providência indicada. Dos 21 resultados sinalizados na amostra, 12 justificaram encaminhamento, quatro puderam ser encerrados e cinco ficaram inconclusivos. A leitura encerrou os sete controles sem sinal. Em Loanda, o edital previa caixas com dez resmas de papel A4, enquanto o cadastro eletrônico indicava embalagem de 500 folhas. A unidade precisa ser conciliada com a proposta antes de comparar os preços.

Cada estrato contribuiu com sete fichas. A frequência observada depende dessa distribuição e do julgamento exploratório. A validação por dois revisores independentes continua prevista no [protocolo](casos/PROTOCOLO.md). Os [quatro exemplos dirigidos iniciais](casos/revisao_documental.csv) também permitem consultar o termo de referência, o local de entrega ou a composição de um lote.

## Resultados da validação

O erro absoluto mediano por unidade caiu de R$ 0,6025 para R$ 0,5000 no teste de 2025 (2.146 resultados, 1.646 compras). A comparação pareada por compra deu p bilateral de 0,0063. O modelo por volume reduziu o erro mediano em quatro dos oito materiais. O [resultado extremo do Paraná](casos/extremo_paracetamol_pr.md) corresponde à escala de um lote. Ao retirar esse registro, os erros médios da referência e do modelo passaram para R$ 31,98 e R$ 31,85. [Teste e sensibilidade](dados/validacao_h2.csv) · [Resultados por material](dados/validacao_h2_por_material.csv)

O painel ordena a fila pelos preços nominais registrados. No cenário retrospectivo com os preços em reais de dezembro de 2024 pelo IPCA, a regra de preço sinaliza 241 resultados, ante 253 no cenário nominal. Mantidas as regras de lote e recorrência, a fila passa de 274 para 262 resultados. [Comparação por material](dados/sensibilidade_r1_ipca.csv) · [Registros que mudaram](dados/mudancas_r1_ipca.csv)

## Executar no Google Colab

Abra o [notebook da versão v1.0.3](https://colab.research.google.com/github/asmunck/triagem-compras-publicas/blob/v1.0.3/analise_compras.ipynb) e selecione **Ambiente de execução → Executar tudo**. A primeira célula carrega o painel e as tabelas da [mesma versão](https://github.com/asmunck/triagem-compras-publicas/tree/v1.0.3). Se o serviço estiver indisponível, selecione o ZIP de código e dados dessa versão.

As três vistas em Python, as tabelas e o cenário ficam salvos no notebook. Altere os campos da seção **Filtros** e reexecute as células seguintes para outro recorte. Na última célula, o painel HTML oferece filtros e fichas interativas.

## Reproduzir localmente

Use Python 3.10 e um ambiente virtual ativo. Na pasta do projeto, instale as versões de [requirements.txt](requirements.txt). Os comandos abaixo recalculam a base e os dois testes de sensibilidade, geram o painel e executam o notebook. No Colab, o ambiente é administrado pelo serviço.

```text
python -m pip install -r requirements.txt
python src/triagem.py
python src/verificar_dados.py
python src/avaliar_h2.py
python src/avaliar_ipca.py
python src/gerar_painel.py
jupyter nbconvert --to notebook --execute --inplace analise_compras.ipynb
python testes/test_painel.py
```

O pipeline lê o material congelado em `dados/fonte` e gera os produtos analíticos. Os limites de suporte e as apresentações estão em `config/materiais.json`. As figuras das três vistas estão em `figuras`. [Documentação oficial do Compras.gov.br](https://dadosabertos.compras.gov.br/swagger-ui/index.html)
