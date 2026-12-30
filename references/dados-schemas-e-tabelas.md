# Referência: Dados Tabulares, Schemas, Notebooks e Payloads

Use este guia ao compactar JSON, YAML, CSV, TSV, tabelas, schemas SQL/GraphQL/MCP, notebooks `.ipynb` e planilhas mantendo reconstrução exata campo a campo.

## 1. Hierarquia Empírica de Serialização (`o200k_base`)
Medição verificada em 20 registros idênticos (`tiktoken`):
- **TSV:** `288` tokens (`-69,7%` vs. JSON pretty; `-49,6%` vs. JSON minificado)
- **CSV:** `315` tokens
- **TOON tabular:** `340` tokens
- **Tabela Markdown:** `390` tokens
- **JSON minificado:** `571` tokens
- **Markdown-KV:** `664` tokens
- **YAML:** `704` tokens
- **JSON pretty:** `951` tokens

## 2. Escolha do Formato por Escala e Estrutura
- **Até `100` linhas simples (sem mesclagem):** converta JSON/YAML/tabelas para **TSV** (ou **CSV** quando houver tabs no conteúdo). Cada nome de coluna aparece uma única vez no cabeçalho, com `100%` de reconstrução *lossless*.
- **De `100` a `1.000+` linhas:** CSV contínuo perde alinhamento posicional (`44,3%` de acurácia). Repita o cabeçalho a cada `N` linhas ou converta para **Markdown-KV** (`chave: valor` por bloco, `60,7%`) quando a precisão por célula for prioritária.
- **Células mescladas (`colspan`/`rowspan`) ou multi-cabeçalho:** use **`LTEM`** (*LLM-friendly Table-Enhanced Markdown*, `arXiv:2610.29188`) ou achate cabeçalhos compostos (`Grupo_Subcoluna`) em vez de HTML/LaTeX.
- **Texto estruturado sempre acima de imagem:** tabelas complexas em imagem derrubam recuperação de linha para `< 12%` EM; extraia para formato textual estruturado sempre que possível.

## 3. Schemas SQL, GraphQL e Ferramentas MCP
- **SQL (`M-Schema`):** substitua `CREATE TABLE` verboso por hierarquia compacta preservando nomes exatos, tipos, `PK`, `FK->tabela.coluna` e valores de `enum`:
  ```text
  [Schema: public]
  # orders: (id:BIGINT, PK) (user_id:BIGINT, FK->users.id) (status:VARCHAR, ex: open|paid)
  ```
  Mantenha todas as chaves estrangeiras intactas para preservar caminhos de `JOIN`.
- **GraphQL:** entregue apenas os tipos e campos necessários com `typeDepth` limitado (`<= 2`) em vez de despejar o schema inteiro.
- **MCP e definições de tools:** use assinaturas mínimas (`nome(param:tipo)->retorno`) e referências sob demanda (`resource_link`), reduzindo sobrecarga de `5x` a `15x` antes do primeiro turno.

## 4. Notebooks (`.ipynb`), Planilhas e Exemplo JSON -> TSV
- **`.ipynb`:** elimine JSON de metadados e blobs `base64`; entregue em blocos sentinela curtos (`@@cell code`, `@@output`) mantendo `shape + colunas` de DataFrames e a linha final útil de *tracebacks*.
- **Planilhas esparsas:** remova células vazias em bloco e preserve apenas coordenadas/âncoras estruturais com rótulos e valores reais.

```tsv
id	cliente	status	total_brl	uf
PED-104	Ana Costa	enviado	249.90	PE
PED-105	Bruno Lima	pendente	89.50	SP
```
