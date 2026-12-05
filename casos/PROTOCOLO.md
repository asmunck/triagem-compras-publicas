# Revisão documental da fila de compras

A revisão examinou o que justificava uma providência em cada compra. Para cada resultado, a ficha identifica o item e o fornecedor, cita a fonte consultada e explica a decisão. A comparação usa a apresentação comercial, a quantidade, o preço homologado e, conforme o sinal, a composição do lote ou as condições das compras próximas.

## Seleção e desfechos

A amostra reúne 28 resultados de item por fornecedor. Em cada estrato, o programa ordenou as chaves de item e fornecedor pelo hash SHA-256 com semente fixa e selecionou as sete primeiras. Os quatro estratos têm o mesmo peso na amostra, embora tenham tamanhos distintos na base. Os 280 resultados sem referência comparável ficaram fora da seleção. [Plano amostral](plano_amostral.csv)

| Estrato | Resultados na base | Fichas | Encaminhar | Encerrar | Inconclusivo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prioridade alta | 7 | 7 | 6 | 0 | 1 |
| Prioridade média | 246 | 7 | 4 | 0 | 3 |
| Prioridade contextual | 21 | 7 | 2 | 4 | 1 |
| Controle sem sinal | 1.872 | 7 | 0 | 7 | 0 |
| **Total** | **2.146** | **28** | **12** | **11** | **5** |

**Encaminhar** indica uma providência específica sustentada pelo documento, como obter o preço de um subitem contratado em lote. **Encerrar** indica que as fontes esclareceram a questão examinada. **Inconclusivo** indica que a informação disponível deixou abertas explicações diferentes para o sinal. Os números descrevem as providências identificadas na amostra. O estudo não apurou a existência de irregularidades nos processos.

## Conferência do autor

O autor leu os fundamentos registrados nas 28 fichas e aprovou os desfechos. Em três compras, cotejou também os dados com as fontes. [Fichas e decisões](fichas_revisao.csv) · [Documentos e fundamentos de cada caso](leitura_exploratoria.csv)

| Ficha | Evidência conferida | Desfecho |
| --- | --- | --- |
| Dipirona em Fortaleza, `02b9b0dca815` | A estimativa foi de R$ 0,21 por comprimido. A pesquisa de preços e o resultado do item registraram 15.000 comprimidos a R$ 0,18, total de R$ 2.700,00. | Encerrar |
| Teclado USB, `0f16251857e2` | Os 12 teclados foram estimados a R$ 87,00 e homologados a R$ 73,52, total de R$ 882,24. O edital especificou Logitech K120 ou similar. A pesquisa informou a marca Logitech, sem identificar o modelo fornecido. | Inconclusivo |
| Papel A4 em São Pedro da Aldeia, `5ca170e3fdd0` | O termo estimou 200 resmas a R$ 26,74. A homologação de R$ 8.850,00 abrange vários materiais. A proposta discriminada permitiria identificar o valor da resma. | Encaminhar |

Antes da seleção amostral, quatro casos serviram para examinar a apresentação comercial, o destino de entrega, a composição do lote e a data de resultado. Dois deles também aparecem na amostra. O lote de paracetamol do Paraná foi examinado separadamente na análise do erro de previsão. [Quatro casos iniciais](revisao_documental.csv) · [Lote do Paraná](extremo_paracetamol_pr.md)

## Reprodução da seleção

A partir da raiz do projeto, `python src/gerar_amostra_revisao.py --saida amostra_temporaria` gera o plano e um formulário vazio em outra pasta. A seleção pode ser reproduzida comparando os identificadores das fichas e seus estratos com o plano publicado. Ao abrir os CSVs em uma planilha, use ponto e vírgula como delimitador e importe `id_compra_item` como texto para preservar os 22 dígitos.
