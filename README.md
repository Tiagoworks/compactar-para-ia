# Compactar para IA

Skill Agent universal em PT-BR para reduzir tokens de qualquer texto, prompt, arquivo de regras, histórico de conversa, PDF, tabela, JSON ou schema com **100% de preservação de informação** e foco exclusivo no entendimento por LLMs.

Esta skill passou por **compactação e otimização de instruções com carregamento progressivo sob demanda**, mantendo precisão máxima de compressão **sem encher a janela de contexto**.

## O que esta skill faz

- **Determinístico por script, inteligência só na IA:** converte `JSON -> TSV`, limpa ruído mecânico de PDF, mede tokens reais (`tiktoken`) e audita perda de invariantes em Python com custo zero de IA; aciona o modelo apenas na compressão semântica.
- **Conferência obrigatória com correção cirúrgica:** toda saída que passa pela IA é auditada; se algum dado faltar, corrige apenas o bloco específico afetado até fechar perda zero (`PASS`), economizando tokens.
- **Compressão sem perda para IA:** corta redundância linguística mantendo fatos, regras, números, datas, entidades, IDs e exceções intactos, mesmo que o resultado fique telegráfico para humanos.
- **Carregamento progressivo por tipo de conteúdo:** abre apenas 1 referência curta sob demanda (`prompts-e-regras`, `historico-de-conversas`, `pdf-e-documentos-longos`, `dados-schemas-e-tabelas` ou `multilingue-e-alta-precisao`).

## Estrutura de arquivos

```text
compactar-para-ia/
├── SKILL.md
├── README.md
├── LICENSE
├── references/
│   ├── prompts-e-regras.md
│   ├── historico-de-conversas.md
│   ├── pdf-e-documentos-longos.md
│   ├── dados-schemas-e-tabelas.md
│   └── multilingue-e-alta-precisao.md
└── scripts/
    ├── compact_deterministic.py
    └── count_tokens.py
```

## Comandos dos scripts

```bash
# Pré-processamento determinístico (JSON -> TSV ou limpeza de PDF)
python3 scripts/compact_deterministic.py --json-to-tsv dados.json
python3 scripts/compact_deterministic.py --clean-pdf documento.txt

# Auditoria determinística de perda de invariantes + medição real de tokens
python3 scripts/compact_deterministic.py --audit --before original.txt --after compactado.txt
python3 scripts/count_tokens.py --before original.txt --after compactado.txt --json
```

## Licença

MIT (`LICENSE`).
