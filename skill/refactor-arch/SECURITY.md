# SECURITY.md — postura de segurança da skill `refactor-arch`

Auditoria semântica desta skill contra o **OWASP Agentic Skills Top 10 (v0.5, jun/2026)** —
AST01…AST10. Documento legível por humano, scanner e processo de governança.

## Identidade

| Campo                   | Valor                                                                                        |
| ----------------------- | -------------------------------------------------------------------------------------------- |
| Nome                    | `refactor-arch`                                                                              |
| Versão                  | `1.0.0`                                                                                      |
| Autor                   | Lucas Biason                                                                                 |
| Plataformas             | Claude Code, Gemini CLI (mesma `SKILL.md`)                                                   |
| Dependências de runtime | **nenhuma** (só markdown + `references/`)                                                    |
| `risk_tier`             | **L2 — elevated** (escreve/reestrutura arquivos do alvo, sob gate humano; não destrói dados) |
| Distribuição            | cópia de arquivo via `install-skill.sh` (não publicada em registry)                          |

Escala de `risk_tier` (OWASP): L0 safe · L1 low · L2 elevated · L3 destructive.

## Modelo de permissão (least privilege)

| Recurso             | Permissão    | Escopo                                                                                                                          |
| ------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| Leitura de arquivos | sim          | árvore do projeto-alvo + as próprias `references/`                                                                              |
| Escrita de arquivos | sim (Fase 3) | **somente** a árvore de código do projeto-alvo                                                                                  |
| Escrita proibida    | —            | `SOUL.md`, `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/`, `.gemini/`, `settings.json`, e paths fora do projeto |
| Rede                | **nenhuma**  | a skill não baixa nem chama nada externo                                                                                        |
| Shell/execução      | limitada     | só para **subir o projeto-alvo** e exercitar endpoints na validação da Fase 3                                                   |
| Gate humano         | obrigatório  | Fase 2 pausa antes de qualquer escrita                                                                                          |

Estes limites são reafirmados como instrução no `SKILL.md` (seção "Limites de segurança"), de modo que
o agente os obedece em execução — não são apenas documentação.

## Postura por risco (AST01–AST10)

| AST                          | Severidade | Veredito                        | Como esta skill trata                                                                                                   |
| ---------------------------- | ---------- | ------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| AST01 Malicious Skills       | Critical   | **PASS**                        | Sem payload oculto, sem download/execução externa, sem seção "Prerequisites" de comandos; markdown auditável            |
| AST02 Supply Chain           | Critical   | **PASS (lado autor)**           | Zero dependências na skill e no harness (stdlib). Provenance de registry: N/A (não publicada)                           |
| AST03 Over-Privileged        | High       | **Mitigado**                    | Manifesto de permissão acima + guardrails no `SKILL.md`: escrita restrita ao projeto; identidade/config intocáveis      |
| AST04 Insecure Metadata      | High       | **Mitigado**                    | `description` honesta, sem ASCII-smuggling/base64/zero-width; `risk_tier` e autoria declarados aqui                     |
| AST05 Unsafe Deserialization | High       | **PASS**                        | `run_e2e.py` só stdlib, sem `yaml.load`/`pickle`/`eval`; o frontmatter é parseado pelo host                             |
| AST06 Weak Isolation         | High       | **N/A (plataforma) + guia**     | Sandbox do host é da plataforma. Guia: rodar em branch git dedicada; o harness isola os apps (process group + `killpg`) |
| AST07 Update Drift           | Medium     | **Mitigado**                    | `version` declarada; re-sincronizar com `install-skill.sh` reinstala a fonte única (evita cópias derivadas)             |
| AST08 Poor Scanning          | Medium     | **PASS**                        | Markdown legível, sem ofuscação — auditável por scanner semântico. Esta auditoria é a evidência                         |
| AST09 No Governance          | Medium     | **N/A (enterprise) + metadata** | Governança SOC é do operador; a skill entrega metadata governável (nome, versão, autor, risk_tier, permissões)          |
| AST10 Cross-Platform Reuse   | Medium     | **Mitigado**                    | Claude e Gemini instalam da **mesma `SKILL.md`** → paridade de conteúdo e de metadata garantida por construção          |

## Fora de escopo (deliberado)

Controles do lado de **registry/plataforma/enterprise** — assinatura ed25519, transparency logs, sandbox
de host obrigatório, scanner automatizado de registry, inventário SOC/CMDB — **não** são implementados
aqui porque esta é uma skill autoral distribuída por cópia num repositório de estudo, não publicada num
marketplace. Reconhecer o limite é mais honesto que replicar o controle sem o contexto que o justifica
(AST02/AST06/AST08/AST09, lado plataforma).

## Verificação e re-sincronização (contra drift — AST07)

```bash
# Reinstala a fonte única nos alvos (Claude e/ou Gemini), evitando cópias derivadas:
bash install-skill.sh <projeto-alvo> --tool claude --force
bash install-skill.sh <projeto-alvo> --tool gemini --force
```

A fonte de verdade é sempre `skill/refactor-arch/` neste repositório; as cópias em `.claude/skills/` e
`.gemini/skills/` são derivadas e devem ser re-sincronizadas após qualquer alteração da fonte.
