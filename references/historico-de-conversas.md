# Referência: Histórico de Conversas e Handoff

Use este guia ao compactar transcrições de chat, históricos longos para colar em outra sessão ou pacotes de passagem (*handoff*) entre agentes, preservando 100% do estado real sem resumir fatos críticos.

## 1. Estrutura Canônica para Continuidade por IA
Organize o histórico compactado sempre em 5 blocos fixos, nessa ordem exata:

```text
[Regras fixas]         <- restrições, preferências, proibições e critérios literais
[Estado atual]         <- objetivo, progresso concluído com arquivo:linha e versões
[Decisões e descartes] <- escolhas fechadas + caminhos rejeitados com motivo técnico
[Dados e artefatos]    <- tabelas TSV, IDs, URLs, comandos e resultados reais de testes
[Pendências + Cauda]   <- próximos passos em ordem + últimos turnos recentes verbatim
```

## 2. Compactação Assimétrica dos Dois Lados do Chat
Trate turnos antigos de usuário e de agente com regras distintas para eliminar ruído sem apagar nenhum fato:

- **Turnos antigos do usuário (`U:`):** extraia intenção exata, requisitos, restrições, preferências explícitas, datas, valores e parâmetros literais. Corte saudações, hesitações e repetições já consolidadas.
- **Turnos antigos do agente (`A:`):** extraia conclusões verificadas, ações executadas, nomes exatos de arquivos/funções, saídas relevantes de ferramentas e erros ainda abertos. Corte preâmbulos, explicações didáticas longas e tentativas falhas já superadas (registre o descarte em 1 linha em `[Decisões e descartes]` para impedir repetição).
- **Cauda recente (`últimos 2 a 4 turnos`):** preserve literalmente os turnos mais recentes ainda em andamento para manter continuidade imediata de pronomes e contexto fino.

## 3. Higiene de Dados, Payloads e Retomada Fiel
- **Logs, diffs e JSONs no histórico:** converta listas repetitivas em `TSV` ou substitua saídas gigantes por registro factual de 1 linha + comando exato para reobter o conteúdo (`[REF: origem=... | fato=... | cmd=...]`).
- **Separação de estado verificado vs. pendente:** marque explicitamente o que foi executado/testado com resultado real separado do que está pendente.
- **Hierarquia da verdade na retomada:** em projetos com repositório, inclua os caminhos relativos `arquivo:linha` e o último comando validado para que o próximo agente confirme no disco antes de editar.
- **Substituição em vez de empilhamento:** ao atualizar um histórico já compactado, gere uma versão consolidada única substituindo a anterior em vez de empilhar resumos sobre resumos.
- **Higiene de segurança:** substitua eventuais segredos, chaves de API, tokens ou senhas por `<REDACTED>` antes de entregar o bloco final.

## 4. Exemplo Curto de Saída para IA
```text
[Regras fixas]
- Stack: Node 22 + Postgres | nunca alterar migrações antigas
[Estado atual]
- Feito: src/auth/jwt.ts:42 (refresh token) | pytest: 18/18 PASS
[Decisões e descartes]
- Descartado Redis para sessão (custo extra); usando tabela sessions
[Dados e artefatos]
- [REF: origem=npm test | fato=2 falhas em billing.spec.ts:88 | cmd=npm test -- billing.spec.ts]
[Pendências + Cauda]
- 1. Corrigir billing.spec.ts:88 | U(último): "Corrige o timeout do webhook agora."
```
