# Template do Relatório de Auditoria (Fase 2)

Formato do relatório salvo em `reports/audit-project-{N}.md`. Use **markdown limpo** — sem caixas ASCII
(`====`), sem emojis. As linhas de cada achado vão em **lista** para não concatenarem ao renderizar.

## Regras

- **Fase 1 (análise):** tabela `Atributo | Valor` (linguagem, framework, banco, domínio, arquitetura, arquivos, tabelas).
- **Fase 2 (auditoria):**
  - uma linha com o **total** e a **contagem por severidade**;
  - uma **tabela-resumo** dos achados: `# | Severidade | Anti-pattern (AP-NN) | Local`;
  - o **detalhamento** por achado: subtítulo + itens de lista `Local`, `Descrição`, `Impacto`, `Correção`.
- Achados **ordenados CRITICAL -> LOW**; cada um cita o `AP-NN` do catálogo e o `arquivo:linha` exato.
- Termina com a seção **Gate — Fase 3** (a refatoração só ocorre após aprovação humana).

## Esqueleto

```markdown
# Relatório de Auditoria — <projeto>

Saída das Fases 1 e 2 da skill refactor-arch. Não modifica nada; aguarda aprovação para a Fase 3.

## Fase 1 — Análise

| Atributo    | Valor |
| ----------- | ----- |
| Linguagem   | ...   |
| Framework   | ...   |
| Banco       | ...   |
| Domínio     | ...   |
| Arquitetura | ...   |
| Arquivos    | ...   |
| Tabelas     | ...   |

## Fase 2 — Auditoria

**<N> achados** — CRITICAL: <n> · HIGH: <n> · MEDIUM: <n> · LOW: <n>.

| #   | Severidade | Anti-pattern | Local         |
| --- | ---------- | ------------ | ------------- |
| 1   | CRITICAL   | ... (AP-NN)  | arquivo:linha |

### Detalhamento

#### 1. <título> — CRITICAL (AP-NN)

- **Local:** arquivo:linha
- **Descrição:** ...
- **Impacto:** ...
- **Correção:** T-NN — ...

## Gate — Fase 3

Critérios atingidos? A Fase 3 (refatoração para MVC + validação de boot/endpoints) só ocorre após aprovação.
```
