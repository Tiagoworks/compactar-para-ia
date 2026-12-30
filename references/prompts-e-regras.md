# Referência: Prompts, Regras de Agentes e Travas de segurança

Use este guia ao compactar system prompts, `AGENTS.md`, `CLAUDE.md`, skills, políticas operacionais e instruções de raciocínio.

## 1. System Prompts e Arquivos de Regras
- **Enxugamento comprovado:** arquivos prolixos ou gerados sem critério elevam custo em `+20%` a `+23%` por exploração extra de ferramentas (`arXiv:2602.11988v3`). Regras enxutas reduzem tempo mediano em `28,64%` e tokens de saída em `16,58%` (`arXiv:2601.20404`).
- **Estilo imperativo enxuto:** converta frases explicativas (*"É importante lembrar que você deve sempre verificar..."*) em comandos curtos diretos (*"Verifique X antes de Y"*). Em `o200k_base`, estilo enxuto em PT-BR corta `~29%` dos tokens mantendo aderência.
- **Carregamento progressivo raso:** organize arquivos grandes em um índice fino com ponteiros objetivos (`se X -> abra Y`), mantendo profundidade enxuta para evitar perda de acurácia (`arXiv:2607.17598`).
- **Mantenha o porquê só quando evita erro:** preserve justificativas curtas apenas onde o agente quebraria a regra sem entender a causa; corte explicações óbvias.

## 2. Blindagem de Travas de segurança e Restrições
- **Constraint Pinning (`arXiv:2606.22528v2`):** coloque restrições negativas (`nunca`, `proibido`), regras de segurança, PII e exceções (`salvo se`, `exceto`) em bloco fixo no topo (`[Regras fixas]`), separado do texto compactado. Fixar `~40` a `60` tokens restaura violações de `50%` para `0%`.
- **Defesa contra *Compaction-Eviction*:** mantenha o bloco `[Regras fixas]` fora de qualquer camada que receba saídas de ferramentas ou texto externo, impedindo que instruções embutidas em logs removam políticas.
- **Ordem estável para *Prefix Cache* (`arXiv:2611.22238`):** organize sempre na sequência `[Regras fixas] -> [Definições/Ferramentas] -> [Contexto variável]`.
- **Critério econômico de reescrita:** só reescreva um prefixo já em cache quando a economia acumulada nos turnos seguintes superar o custo único de *cache miss* (em geral sessões `> 4.000` tokens ou `> 20` turnos).

## 3. Orçamento de Raciocínio (*CoT Budgeting*)
- **Redução segura:** padrões concisos de rascunho (*Chain of Draft* / *Sketch-of-Thought*) cortam `67%` a `84%` dos tokens de raciocínio preservando acurácia.
- **Controles nativos primeiro:** quando a API oferecer parâmetro nativo (`thinking.type: "adaptive"`, `effort`, `thinkingLevel`), prefira esse controle a impor limites rígidos em texto no prompt, evitando efeito rebote e queda abrupta de acurácia.
- **Estrutura de entrega para regras:** use rótulos curtos (`[Papel]`, `[Regras fixas]`, `[Fluxo]`, `[Saída]`), listas paralelas sem prosa de transição e exemplos mínimos apenas quando definirem formato exato.

## 4. Exemplos de Transformação (Sem Perda)

### System Prompt
```text
Papel: assistente técnico.
[Regras fixas]
- Pedir ID do pedido antes de consultar banco.
- Nunca expor tokens ou senhas.
- Erro 503: retentar até 2x; persistindo, avisar usuário.
```

### Índice `AGENTS.md` / `CLAUDE.md`
```text
[Regras fixas]
- Comandos: pnpm test:unit | pnpm build
- Proibido editar db/prod_schema.sql ou rodar rm -rf
[Rotas sob demanda]
- Auth/JWT -> docs/auth.md
- Billing -> docs/billing.md
```
