# Referência: PDFs e Documentos Longos

Use este guia ao compactar PDFs extraídos, DOCX, HTML, artigos, relatórios, manuais ou apostilas para envio a LLMs sem perda de dados nem de estrutura.

## 1. Formato Alvo: Markdown Estrutural Mínimo
Estudos comparativos de formato de entrada para LLMs mostram que **Markdown limpo** entrega a menor contagem de tokens e a maior acurácia de recuperação frente a PDF texto puro, DOCX e HTML (que desperdiça tokens em tags de layout).

- **Converta hierarquia em `#`, `##`, `###`:** preserve a árvore de seções original usando apenas marcadores curtos, mantendo o vínculo entre cada parágrafo e seu título-pai.
- **Limpe apenas ruído de diagramação:** remova quebras de linha artificiais no meio de frases, hifenização de quebra de coluna, cabeçalhos/rodapés repetidos em toda página, marcas d'água e números de página soltos.
- **Preserve notas de rodapé com conteúdo:** mova notas que contenham exceções, fontes, fórmulas ou valores para logo abaixo do trecho a que se referem (`[Nota: ...]`).

## 2. Tabelas, Números e Unidades em PDFs
Texto achatado de PDF destrói a relação entre rótulo e coluna e induz alucinação numérica.

- **Reconstrua toda tabela explicitamente:** converta tabelas simples (`< 100` linhas) para `TSV` ou tabela Markdown compacta mantendo título, moeda e unidade de medida (`USD`, `R$`, `%`, `mm`) na primeira linha junto à tabela.
- **Tabelas quebradas entre páginas:** una as partes em uma única tabela contínua eliminando cabeçalhos duplicados de quebra de página; se passar de `100` linhas, repita o cabeçalho em blocos ou use `Markdown-KV`.
- **Células mescladas ou multi-cabeçalho:** explicite o cabeçalho combinado em cada coluna (`2025_Receita`, `2026_Receita`) ou use `LTEM`, mantendo 100% das relações sem depender de layout visual.
- **Referências a gráficos e figuras:** mantenha legendas, eixos, rótulos de dados e valores citados no corpo (`[Fig 2: ...]`), sem descartar números que apareçam só na legenda.

## 3. Compactação Densa do Corpo Textual
- **Troque prosa burocrática por fatos estruturados:** condense parágrafos introdutórios longos em `Tópico: fato 1; fato 2; condição -> efeito`, preservando todas as datas, nomes, artigos, cláusulas, porcentagens e exceções.
- **Preserve fronteiras para chunking:** quando o documento exigir divisão em partes, repita o caminho hierárquico no topo de cada bloco (`[Seção > Subseção]`) para evitar perda de referência no meio do contexto (*lost in the middle*).
- **Limite seguro em documentos críticos:** para relatórios financeiros, editais, normas técnicas ou contratos em PDF, aplique compressão conservadora (`2x` a `3x`), mantendo trechos de obrigação e exceção literais.

## 4. Exemplos de PDF para Markdown + TSV

### Tabela achatada + nota de rodapé
```text
[Relatório Anual ACME > Resultados Financeiros (USD)]
Item	2025	2026
Receita	810.000	930.000
Despesas	520.000	610.000
Lucro Líquido	290.000	320.000
[Nota 1: inclui ajuste cambial]
```

### Chunk com caminho hierárquico
```text
[Manual Técnico > Cap. 3 Instalação > 3.2 Requisitos]
OS: Linux x86_64 >= 5.15 | RAM: >= 8 GB | Disco: >= 20 GB SSD | Porta: 8443/TCP
Exceção: ambiente containerizado dispensa systemd.
```
