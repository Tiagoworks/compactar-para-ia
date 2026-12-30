---
name: compactar-para-ia
description: "Skill Agent Compactar para IA: reduz tokens de qualquer texto para consumo direto por LLMs sem perder nenhuma informação, fato, regra, número, entidade ou exceção, priorizando entendimento máximo da IA mesmo que fique seco ou enxuto para humanos. Executa o determinístico por script (JSON para TSV, limpeza de PDF, tiktoken e auditoria de perda) e usa a IA só na compressão semântica com conferência e correção cirúrgica da parte afetada. Acione pelo contexto em qualquer variação natural como 'compacta isso pra IA', 'reduz os tokens', 'enxuga esse texto/PDF/chat pra caber no contexto', 'comprime sem perder nada pra mandar pra outro modelo' ou qualquer pedido equivalente sem frase exata. Cobre textos, prompts, regras, históricos/passagens de bastão, PDFs, tabelas, JSON, schemas e alta precisão. Não use para criar prompts sem foco em tokens (prompt-studio), humanizar texto para pessoas (escrita-humana)."
license: MIT
metadata:
  author: Tiagoworks
  url: https://github.com/Tiagoworks
---
# Compactar para IA

Reduza ao máximo a contagem de tokens de qualquer texto mantendo **100% da informação original** para leitura direta por modelos de linguagem. O alvo é eficiência e precisão de máquina, mesmo quando o resultado ficar enxuto, seco ou pouco agradável para leitura humana.

## 1. Divisão Clara: Script Determinístico vs. IA

- **Script primeiro (custo zero de IA):** execute por script tudo que é mecânico (`scripts/compact_deterministic.py` para `JSON -> TSV`, limpeza de quebras/hifenização/numeração de PDF e auditoria de invariantes; `scripts/count_tokens.py` para contagem real `o200k_base`/`cl100k_base` e alertas de `ALL CAPS`/acentos).
- **IA só onde exige inteligência:** use o modelo apenas para reescrita enxuta de prosa, condensação assimétrica de históricos, reconstrução semântica de seções e conversão de schemas complexos.
- **Execução proporcional ao input:** escolha sempre o nível mínimo necessário na Seção 4 (Nível 1: 100% determinístico; Nível 2: fluxo linear com gate de perda zero; Nível 3: fatiamento com loop de correção cirúrgica até `PASS`, teto de 3 rodadas).
- **One-shot sem travar:** entregue sempre a saída compactada sem pausar para perguntas e feche a resposta com o bloco obrigatório de dúvidas, ambiguidades e premissas assumidas.

## 2. Princípios Comprovados (Sempre Ativos)

1. **Compressão sem perda semântica:** preserve integralmente todo fato, decisão, número, data, unidade, entidade, ID, caminho de arquivo, comando, condição (`se`/`quando`) e exceção (`salvo se`/`exceto`). Corte apenas redundância linguística, conectivos vazios, preâmbulos e repetições de rótulos.
2. **Formato para IA, não para humano:** reescreva prosa longa em estilo enxuto denso, pares `chave: valor`, listas curtas, `TSV` ou hierarquia Markdown mínima (`#`/`##`), usando símbolos universais (`->`, `|`, `:`, `;`) onde encurtam sem ambiguidade.
3. **Blindagem de regras críticas (*Constraint Pinning*):** isole no topo, em bloco fixo (`[Regras fixas]`), toda restrição negativa (`nunca`/`proibido`), segurança, PII e exceção obrigatória (evita *Governance Decay* de `0%` para `50%`).
4. **Prefixo imutável (*Prefix Prompt Caching*):** mantenha o conteúdo fixo no início e o variável no final (evita *cache miss* de `12,5x` a `80x`).
5. **Tokenização real (`o200k_base`):** mantenha acentos em PT-BR (tirar acento aumenta `+12,9%` tokens) e use caixa mista normal (evite `ALL CAPS`, `+55%` a `+58%`).

### Travas de Preservação (Únicas Proibições)
- Nunca remova regras, proibições, exceções, negações, condições ou valores numéricos para economizar tokens.
- Nunca altere entidades, IDs, caminhos, comandos ou citações literais.
- Nunca remova acentos em PT-BR nem use `ALL CAPS` para ênfase.

## 3. Roteamento de Referências (Carregamento Progressivo)

Leia **apenas** a referência correspondente ao tipo de entrada antes de compactar:

| Tipo de entrada | Referência |
| :--- | :--- |
| System prompts, `AGENTS.md`, `CLAUDE.md`, skills, travas de segurança ou CoT | `references/prompts-e-regras.md` |
| Histórico de conversas, transcrições de chat ou passagem de bastão entre sessões | `references/historico-de-conversas.md` |
| PDFs, DOCX, HTML, artigos, contratos ou documentos longos | `references/pdf-e-documentos-longos.md` |
| Tabelas, JSON, YAML, CSV, schemas SQL/GraphQL/MCP, `.ipynb` ou planilhas | `references/dados-schemas-e-tabelas.md` |
| Textos PT-BR/multilíngues, glossários, jurídico, clínico ou financeiro | `references/multilingue-e-alta-precisao.md` |

## 4. Agent Loop por Nível de Input (Gate de Perda Zero)

Antes de compactar, classifique o input em **1 dos 3 níveis** abaixo e execute apenas o caminho correspondente.

### Nível 1: Dado Estruturado (JSON, tabela, CSV, YAML, TSV)
1. **Caminho 100% determinístico:** converta/enxugue com `scripts/compact_deterministic.py` (`--json-to-tsv` quando aplicável), sem acionar reescrita semântica por IA.
2. **Validação:** rode `scripts/compact_deterministic.py --audit --before original.txt --after compactado.txt` e `scripts/count_tokens.py --before original.txt --after compactado.txt`.
3. **Entrega:** exija `missing_invariants` vazio (`PASS`). Se houver divergência estrutural, corrija o formato determinístico e valide novamente antes de entregar.

### Nível 2: Texto ou Prompt Curto/Médio
1. **Roteamento e limpeza:** abra 1 referência da Seção 3 (se aplicável; texto simples dispensa) e aplique limpeza determinística se houver terminal.
2. **Compressão semântica única:** isole `[Regras fixas]` no topo e comprima prosa redundante mantendo 100% de fatos, números, datas, entidades, condições e exceções.
3. **Auditoria de perda zero:** rode `--audit` + `count_tokens.py` (sem terminal, faça conferência manual item a item) + verificação semântica de regras e negações.
4. **Ajuste se necessário:** se surgir `CORRIGIR`, ajuste apenas o trecho específico faltante e revalide antes de entregar.

### Nível 3: Documento Longo, PDF ou Alta Precisão
1. **Roteamento e fatiamento:** abra a referência adequada (`pdf-e-documentos-longos.md` ou `multilingue-e-alta-precisao.md`), rode `--clean-pdf` (se aplicável) e divida o original em blocos lógicos independentes.
2. **Compressão por bloco:** isole `[Regras fixas]` no topo do documento e compacte bloco a bloco preservando IDs, citações literais, valores, datas e exceções.
3. **Loop de análise e correção cirúrgica (teto de 3 rodadas):**
   ```bash
   python3 scripts/compact_deterministic.py --audit --before original.txt --after compactado.txt
   python3 scripts/count_tokens.py --before original.txt --after compactado.txt
   ```
   - **`PASS` (`missing_invariants` vazio + conferência semântica por bloco ok):** encerre o loop imediatamente e entregue.
   - **`CORRIGIR` (item ausente ou alterado):** analise a causa, reescreva **somente o bloco afetado**, reaplique o patch preservando intactos os blocos já aprovados (`PASS`) e reexecute ambas as auditorias.
   - **`REVISAR` / `TETO_ATINGIDO` (após 3 rodadas sem `PASS`):** encerre sem insistir no loop e liste os blocos e itens ainda pendentes.

### Entrega One-Shot Obrigatória (Todos os Níveis)
Não pause a execução para pedir esclarecimentos. Entregue sempre **4 blocos objetivos**:
1. **Saída compactada pronta** para consumo direto por IA.
2. **Tabela Antes vs. Depois** (`o200k_base`, `cl100k_base`, economia `%`).
3. **Status do gate de perda zero** (`PASS` ou `REVISAR`/`TETO_ATINGIDO` com itens pendentes).
4. **Dúvidas e premissas (obrigatório no final):** bloco curto com ambiguidades do original, premissas assumidas, trechos mantidos na íntegra por cautela ou pontos que ficaram sem entender. Se não houver, escreva: `Nenhuma dúvida ou ambiguidade identificada no original.`

## Autonomia Investigativa, Teste Próprio e Autocura

- **Diagnóstico proativo:** classifique o nível do input (1, 2 ou 3) e mapeie riscos de perda de invariante (números, datas, IDs, condições, exceções, negações, caminhos e regras no topo), perda de acentos em PT-BR e uso de `ALL CAPS`.
- **Teste próprio:** valide toda saída com `scripts/compact_deterministic.py --audit` e `scripts/count_tokens.py` (ou conferência manual item a item sem terminal), medindo perda e economia real em `o200k_base` e `cl100k_base`.
- **Correção cirúrgica com teto:** diante de qualquer `CORRIGIR`, reescreva apenas o bloco específico afetado, reaplique o patch preservando o restante aprovado e reexecute a auditoria em até **3 rodadas** até `PASS` (persistindo divergência, encerre em `REVISAR`/`TETO_ATINGIDO` listando os itens pendentes).
- **Transparência sem bloqueio:** nunca trave o one-shot esperando resposta do usuário; registre toda dúvida, ambiguidade ou premissa assumida no bloco final obrigatório.
