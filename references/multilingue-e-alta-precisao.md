# Referência: Multilíngue (PT-BR) e Domínios de Alta Precisão

Use este guia ao compactar textos em português (ou outros idiomas) e documentos sensíveis de domínio jurídico, clínico/EHR ou financeiro.

## 1. Regras Comprovadas de Tokenização em PT-BR e Multilíngue
- **Acentos intactos em PT-BR:** medição real em `o200k_base` mostra `31` tokens com acentos vs. `35` tokens sem acentos (`+12,9%` mais caro ao remover acentos). Preserve a ortografia acentuada sempre.
- **Caixa mista normal:** `ALL CAPS` eleva tokens em `+55,6%` em PT-BR e `+58,3%` em inglês. Substitua caixa alta por posição fixa no topo (`[Regras fixas]`) ou rótulos curtos.
- **Separação cross-lingual (*PromptQuorum*):** em sistemas multilíngues que buscam economia máxima de tokens de instrução, escreva a lógica estrutural em inglês telegráfico, declare explicitamente o idioma e registro de saída (`PT-BR`, `você`/`senhor`) e mantenha todos os exemplos *few-shot* no idioma-alvo (exemplos em EN derrubam qualidade em `15%` a `20%` e induzem mistura de idiomas).
- **Compressores extrativos em idiomas não-ingleses:** compressores supervisionados apenas em inglês (`LLMLingua-2`) degradam severamente em idiomas não-ingleses (`arXiv:2608.26175v1`). Em PT-BR, aplique reescrita telegráfica estrutural fiel ou compressor nativamente multilíngue.
- **Glossários e memórias de tradução:** inclua somente os termos presentes no trecho atual, em formato `termo_origem -> termo_alvo`.

## 2. Domínios de Alta Precisão (Jurídico, Clínico e Financeiro)
- **Teto conservador (`2x` a `3x`):** em contratos, peças processuais, prontuários e demonstrações financeiras, mantenha compressão leve (`2x` a `3x`) preservando *spans* literais e metadados de origem (documento, cláusula, página, data).
- **Zero *quote cropping*:** preserve todo qualificador modal e condicionante (*"pode contribuir"*, *"salvo se"*, *"exceto quando"*, *"até o limite de"*, *"suspeita de"* vs. *"confirmado"*). Suprimir qualificadores altera o sentido e derruba fidelidade de citações em `40%` a `50%`.
- **Contratos e jurídico:** substitua redação prolixa (*"Fica expressamente acordado..."*, números por extenso repetidos) por estrutura `Hipótese -> Obrigação/Penalidade | Exceção`, mantendo literais prazos, percentuais, índices, multas e artigos citados.
- **Clínico e prontuários (EHR):** mantenha intactos valores exatos com unidade (`3,1 mEq/L`, nunca trocar por *"potássio baixo"*), dosagens, vias, alergias, negações explícitas (*"nega alergia a X"*) e linha do tempo cronológica de admissões/exames.
- **Financeiro:** mantenha moeda, escala (`mil`/`milhões`), período fiscal, sinais (`+`/`-`) e notas explicativas de exceção contábil junto de cada indicador.

## 3. Exemplos de Alta Precisão (Zero Perda)

### Cláusula Contratual
```text
Atraso injustificado parcela (Anexo I) -> multa 2% + juros 1%/mês pro rata die.
Exceção: falha comprovada no sistema de boletos da contratada -> prorroga vencimento em 5 dias úteis sem encargos.
```

### Prontuário Clínico (EHR)
```text
[Admissão 14/12/2026] K+: 3,1 mEq/L | Diagnóstico confirmado: ICC | Suspeita: pneumonia
Alergias: nega alergia a dipirona | Medicação: furosemida 40mg IV 12/12h; enalapril 10mg VO 1x/dia
```

### Indicador Financeiro
```text
[DRE 3T26 | R$ milhões] Receita líquida: 142,8 (+11,4% a/a) | EBITDA ajustado: 31,2 (margem 21,8%)
[Nota 4: exclui efeito não recorrente de R$ 4,5 mi por créditos fiscais]
```

### Regra Cross-Lingual
```text
Role: legal reviewer. Output: formal PT-BR ("senhor/senhora"). Keep all clause numbers verbatim.
```
