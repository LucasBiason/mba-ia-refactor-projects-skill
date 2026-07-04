# Product Requirements Document (PRD)

**Nome do Projeto:** refactor-arch — Skill de Auditoria e Refatoração Arquitetural
**Versão do Documento:** 1.0
**Data:** 2026-06-30
**Status:** Em desenvolvimento

---

## Controle do Documento

| Versão | Data       | Autor        | Alterações     |
| ------ | ---------- | ------------ | -------------- |
| 1.0    | 2026-06-30 | Lucas Biason | Versão inicial |

---

## Sumário Executivo

**Problema:**
Times herdam projetos legados com problemas de arquitetura, segurança e qualidade (God Classes,
credenciais hardcoded, SQL Injection, lógica de negócio nas rotas, N+1, APIs deprecated). Auditar e
refatorar isso manualmente é lento, inconsistente e dependente da experiência de quem executa.

**Solução Proposta:**
Uma **Skill** (Claude Code / Gemini CLI) que, em 3 fases, **analisa** a codebase, **audita** contra um
catálogo de anti-patterns com severidade e localização exata, e **refatora** para o padrão **MVC**,
validando que a aplicação continua funcionando. Agnóstica de tecnologia, de fonte única e instalável em
qualquer projeto.

**Valor de Negócio:**

- Padroniza auditoria + refatoração arquitetural, independente de quem executa e da stack.
- Reduz o tempo de saneamento de um legado de dias para uma sessão assistida.
- Produto reutilizável: uma skill instalável e publicável num banco de skills.

**Métricas de Sucesso:** ver seção 6.

---

## 1. Visão Geral do Projeto

### Contexto

A skill ataca o trabalho repetitivo de avaliar e reestruturar código legado. Em vez de uma checklist na
cabeça do sênior, encapsula o conhecimento (catálogo de anti-patterns, heurísticas de detecção,
guidelines MVC, template de relatório e playbook de transformações) em arquivos de referência que o
agente consulta sob demanda. É validada em 3 projetos-amostra de stacks diferentes.

### Stakeholders

| Stakeholder          | Papel                                   | Interesse                                             | Influência |
| -------------------- | --------------------------------------- | ----------------------------------------------------- | ---------- |
| Desenvolvedor        | Usa a skill no projeto legado           | Auditoria objetiva + refatoração segura               | Alta       |
| Mantenedor de skills | Instala/publica a skill no banco        | Skill desacoplada, instalável e portável              | Alta       |
| Revisor / Tech Lead  | Aprova o relatório antes da refatoração | Achados rastreáveis (arquivo:linha) e gate de revisão | Alta       |
| Avaliador            | Verifica o resultado                    | Evidência reprodutível (antes/depois, boot/endpoints) | Média      |

---

## 2. Objetivos

### Objetivos de Negócio

1. Padronizar auditoria + refatoração para MVC de forma agnóstica de tecnologia.
2. Entregar a skill como produto instalável e portável (Claude Code e Gemini CLI).
3. Garantir que a refatoração preserve o comportamento (a aplicação continua subindo e respondendo).

### Objetivos do Usuário

1. **Desenvolvedor:** rodar um comando e receber auditoria priorizável + refatoração validada.
2. **Mantenedor:** instalar a skill em qualquer projeto com um script idempotente.
3. **Revisor:** revisar o relatório e confirmar antes de qualquer modificação.

---

## 3. Personas

### Desenvolvedor que herdou o legado

**Perfil:** precisa sanear um projeto que não escreveu.
**Objetivos:** entender a stack, ver os problemas por severidade com localização exata, refatorar sem quebrar.
**Restrições:** não quer refatorar às cegas; exige confirmar antes de mudar arquivos.

### Mantenedor do banco de skills

**Perfil:** cuida de um repositório de skills reutilizáveis.
**Objetivos:** instalar a mesma skill em vários projetos e em ferramentas diferentes (Claude/Gemini); publicar para reuso.
**Restrições:** a skill precisa ser fonte única e desacoplada — se só funciona em um projeto, está acoplada.

### Revisor / Tech Lead

**Perfil:** aprova mudanças arquiteturais.
**Objetivos:** revisar o relatório de auditoria (achados, severidade, arquivo:linha) e decidir o que refatorar.
**Restrições:** a refatoração só ocorre após aprovação humana explícita.

---

## 4. Requisitos Funcionais

**Legenda MoSCoW:** **MUST** obrigatório · **SHOULD** importante · **COULD** desejável · **WONT** fora desta versão.

| ID     | Nome                                                      | Prioridade | Domínio       | Feature     |
| ------ | --------------------------------------------------------- | ---------- | ------------- | ----------- |
| FR-001 | Detecção de linguagem, framework, banco e domínio         | MUST       | Análise       | F02/F06     |
| FR-002 | Mapeamento da arquitetura atual + resumo (Fase 1)         | MUST       | Análise       | F02/F06     |
| FR-003 | Catálogo de anti-patterns (≥8, severidades distribuídas)  | MUST       | Auditoria     | F01         |
| FR-004 | Detecção de APIs deprecated                               | MUST       | Auditoria     | F01         |
| FR-005 | Relatório de auditoria por severidade com `arquivo:linha` | MUST       | Auditoria     | F04/F06     |
| FR-006 | Pausa + confirmação humana antes de refatorar             | MUST       | Auditoria     | F06         |
| FR-007 | Refatoração para MVC (camadas + config + error handling)  | MUST       | Refatoração   | F03/F05/F06 |
| FR-008 | Validação pós-refatoração (boot da app + endpoints)       | MUST       | Refatoração   | F06/F08     |
| FR-009 | Instalação da skill em projeto-alvo (Claude Code)         | MUST       | Portabilidade | F07         |
| FR-010 | Instalação da skill em projeto-alvo (Gemini CLI)          | MUST       | Portabilidade | F07         |
| FR-011 | Harness E2E reprodutível (inputs → outputs)               | SHOULD     | Validação     | F08         |
| FR-012 | Persistência dos relatórios em `reports/`                 | MUST       | Documentação  | F09         |
| FR-013 | Execução validada nos 3 projetos-amostra                  | MUST       | Validação     | F09         |
| FR-014 | Documentação completa (README A/B/C/D + PRD + specs)      | MUST       | Documentação  | F10         |

Detalhe de cada feature (cenários Given/When/Then + critérios de aceite) em [docs/specs/](specs/).

---

## 5. Requisitos Não Funcionais

| ID      | Categoria         | Prioridade | Descrição                                                                                                                                                           |
| ------- | ----------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| NFR-001 | Agnosticismo      | MUST       | Funciona em Python/Flask e Node.js/Express com as mesmas referências                                                                                                |
| NFR-002 | Manutenibilidade  | MUST       | Arquivos de referência enxutos (carga sob demanda; não pesar a janela de contexto)                                                                                  |
| NFR-003 | Portabilidade     | MUST       | Mesma fonte instalável em Claude Code (`.claude/skills/`) e Gemini CLI (`.gemini/skills/`)                                                                          |
| NFR-004 | Confiabilidade    | MUST       | Instalador idempotente (rodar 2× não quebra)                                                                                                                        |
| NFR-005 | Segurança         | MUST       | Gate humano obrigatório na Fase 2 antes de qualquer modificação                                                                                                     |
| NFR-006 | Verificabilidade  | MUST       | Sucesso só após execução real (boot + endpoints), nunca declarado                                                                                                   |
| NFR-007 | Compatibilidade   | MUST       | Refatoração preserva o comportamento observável dos endpoints                                                                                                       |
| NFR-008 | Usabilidade       | SHOULD     | Documentação em pt-BR; sinais de detecção concretos (`arquivo:linha`)                                                                                               |
| NFR-009 | Segurança (OWASP) | MUST       | Least privilege alinhado ao OWASP Agentic Skills Top 10: escrita restrita ao alvo, sem rede/execução externa, `risk_tier` L2. Ver `skill/refactor-arch/SECURITY.md` |

---

## 6. Métricas de Sucesso

| Métrica                                        | Baseline | Meta             | Método de Medição                          |
| ---------------------------------------------- | -------- | ---------------- | ------------------------------------------ |
| Fase 1 detecta a stack corretamente            | N/A      | 3/3 projetos     | Conferência do resumo da Fase 1            |
| Fase 2 produz ≥ 5 findings com `arquivo:linha` | N/A      | 3/3 projetos     | Contagem no relatório `reports/`           |
| Fase 2 inclui ≥ 1 CRITICAL ou HIGH             | N/A      | 3/3 projetos     | Sumário por severidade do relatório        |
| Fase 2 pausa para confirmação                  | N/A      | 3/3 projetos     | Presença do gate `[y/n]`                   |
| Fase 3 deixa a aplicação funcionando           | N/A      | 3/3 projetos     | `run_e2e.py`: boot + endpoints respondendo |
| Catálogo de anti-patterns                      | 0        | ≥ 8 (entrega 26) | Contagem em `02-antipattern-catalog.md`    |
| Playbook de transformações                     | 0        | ≥ 8 (entrega 12) | Contagem em `05-refactor-playbook.md`      |

---

## 7. Arquitetura de Features (HUB — provides/consumes)

As features declaram **provides/consumes**; o grafo define a ordem de construção (waves).

| ID  | Feature                     | provides                                                           | consumes |
| --- | --------------------------- | ------------------------------------------------------------------ | -------- |
| F01 | Catálogo de anti-patterns   | ≥ 8 anti-patterns, severidades, sinais acionáveis, APIs deprecated | —        |
| F02 | Heurísticas de análise      | regras de detecção (linguagem/framework/banco/arquitetura)         | —        |
| F03 | Guidelines MVC              | camadas-alvo + config + error handling + entry point               | —        |
| F04 | Template de relatório       | formato padronizado da Fase 2                                      | F01      |
| F05 | Playbook de refatoração     | ≥ 8 transformações antes/depois                                    | F01, F03 |
| F06 | SKILL.md (orquestrador)     | a skill (3 fases)                                                  | F01–F05  |
| F07 | Instalador                  | instala a fonte única no alvo (Claude/Gemini)                      | F06      |
| F08 | Harness E2E                 | inputs/outputs + validação boot/endpoints                          | F07      |
| F09 | Execução nos 3 + relatórios | outputs refatorados + `reports/`                                   | F06, F08 |
| F10 | Documentação                | README + PRD + specs                                               | F09      |

```mermaid
flowchart TD
  F01 --> F04
  F01 --> F05
  F03 --> F05
  F02 --> F06
  F01 --> F06
  F03 --> F06
  F04 --> F06
  F05 --> F06
  F06 --> F07 --> F08
  F06 --> F09
  F08 --> F09 --> F10
```

- **Wave 1:** F01, F02, F03 (referências-base). **Wave 2:** F04, F05.
- **Wave 3:** F06. **Wave 4:** F07 → F08. **Wave 5:** F09. **Wave 6:** F10.

---

## 8. Premissas e Dependências

### Premissas

| #     | Premissa                                                         | Justificativa                                   |
| ----- | ---------------------------------------------------------------- | ----------------------------------------------- |
| P-001 | A ferramenta-alvo suporta Custom Skills (SKILL.md + referências) | Base do Claude Code e do Agent Skills do Gemini |
| P-002 | Os 3 projetos de `tests-e2e/inputs/` são fixtures de teste       | Não são código de produção                      |
| P-003 | A refatoração roda em cópia (`outputs/`), preservando o insumo   | Antes/depois reprodutível                       |
| P-004 | A revisão humana do relatório (Fase 2) sempre ocorre             | Segurança; nunca refatorar às cegas             |

### Dependências

| ID      | Dependência                                | Tipo       | Status  |
| ------- | ------------------------------------------ | ---------- | ------- |
| DEP-001 | Claude Code **ou** Gemini CLI instalado    | Ferramenta | Externa |
| DEP-002 | Python 3 (projetos Flask)                  | Runtime    | Externa |
| DEP-003 | Node.js (projeto Express)                  | Runtime    | Externa |
| DEP-004 | `curl` para o harness (probe de endpoints) | Tooling    | Externa |

---

## 9. Restrições

### Técnicas

| ID     | Restrição                                                                 | Impacto                                |
| ------ | ------------------------------------------------------------------------- | -------------------------------------- |
| RT-001 | Nome obrigatório `refactor-arch`; orquestrador `SKILL.md`                 | Convenção das ferramentas              |
| RT-002 | Referências em Markdown, agnósticas de linguagem                          | Heurísticas/catálogo não assumem stack |
| RT-003 | Fonte única em `skill/refactor-arch/`; alvos recebem cópia via instalador | Nunca editar a skill no alvo           |
| RT-004 | Severidades fixas CRITICAL/HIGH/MEDIUM/LOW (MVC + SOLID)                  | Padroniza relatório                    |

### Negócio

| ID     | Restrição                                                       | Impacto                                              |
| ------ | --------------------------------------------------------------- | ---------------------------------------------------- |
| RB-001 | Preservar os caminhos esperados do repositório-base do fork     | Avaliação automatizada espera saídas em paths certos |
| RB-002 | A skill e o PRD não referenciam curso/empresa (conteúdo neutro) | Produto reutilizável e publicável                    |

---

## 10. Fora do Escopo

| #      | Item Excluído                                    | Justificativa                                           |
| ------ | ------------------------------------------------ | ------------------------------------------------------- |
| FE-001 | Suportar toda stack existente                    | Objetivo é provar agnosticismo em 2 stacks              |
| FE-002 | Adicionar funcionalidade de negócio nova         | Apenas reestruturar para MVC, preservando comportamento |
| FE-003 | Frontend/UI                                      | O produto é a skill + harness                           |
| FE-004 | CI/CD e publicação automática no banco de skills | O instalador habilita; publicar é manual                |
| FE-005 | Substituir a revisão humana                      | A confirmação da Fase 2 é obrigatória                   |

---

## 11. Glossário

| Termo                 | Definição                                                                                                      |
| --------------------- | -------------------------------------------------------------------------------------------------------------- |
| **Skill**             | Conjunto `SKILL.md` (orquestrador) + arquivos de referência, instalável numa ferramenta de agente.             |
| **Anti-pattern**      | Padrão recorrente de problema (segurança/arquitetura/qualidade) com sinal de detecção e severidade.            |
| **Severidade**        | Classificação CRITICAL/HIGH/MEDIUM/LOW ancorada em MVC + SOLID.                                                |
| **MVC**               | Arquitetura-alvo: Models (dados), Views/Routes (HTTP), Controllers (fluxo) + Services, Config, Error handling. |
| **Fase 1/2/3**        | Análise / Auditoria (com confirmação) / Refatoração (com validação).                                           |
| **Fixture / insumo**  | Projeto-amostra pristino em `tests-e2e/inputs/` (o "antes").                                                   |
| **Harness**           | `run_e2e.py` — recria outputs, instala a skill e valida boot + endpoints.                                      |
| **provides/consumes** | O que uma feature entrega / consome; base do grafo de dependências.                                            |
| **APIs deprecated**   | Uso de APIs obsoletas/removidas (ex.: `Query.get()` na SQLAlchemy 2.x).                                        |

---

## Documentos Relacionados

- [Análise Manual dos 3 projetos](ANALISE-MANUAL.md)
- [Specs por feature (F01–F10)](specs/)
- [README do produto](../README.md)
- [Postura de segurança da skill (auditoria OWASP AST Top 10)](../skill/refactor-arch/SECURITY.md)

---
