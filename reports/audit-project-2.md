# Relatório de Auditoria — ecommerce-api-legacy

Saída das Fases 1 e 2 da skill `refactor-arch`. Este relatório não modifica nada; aguarda a Fase 3.

## Fase 1 — Análise

| Atributo    | Valor                                                                               |
| ----------- | ----------------------------------------------------------------------------------- |
| Linguagem   | JavaScript (Node.js)                                                                |
| Framework   | Express ^4.18                                                                       |
| Banco       | SQLite3 (`:memory:`)                                                                |
| Domínio     | LMS com checkout (cursos, matrícula, pagamento, relatório financeiro)               |
| Arquitetura | God Object: `AppManager` concentra DB + rotas + negócio + dados + auth; sem camadas |
| Arquivos    | 3 em `src/` (`app.js`, `AppManager.js`, `utils.js`) — ~180 linhas                   |
| Tabelas     | users, courses, enrollments, payments                                               |

## Fase 2 — Auditoria

**11 achados** — CRITICAL: 3 · HIGH: 3 · MEDIUM: 3 · LOW: 2.

| #   | Severidade | Anti-pattern                                     | Local                     |
| --- | ---------- | ------------------------------------------------ | ------------------------- |
| 1   | CRITICAL   | Credenciais hardcoded (chave `pk_live_`) (AP-01) | src/utils.js:1-7          |
| 2   | CRITICAL   | God Object (AP-04)                               | src/AppManager.js:4-141   |
| 3   | CRITICAL   | Crypto quebrada (base64 ≠ hash) (AP-03)          | src/utils.js:17-23        |
| 4   | HIGH       | Lógica de negócio no route handler (AP-06)       | src/AppManager.js:28-78   |
| 5   | HIGH       | Endpoint admin financeiro sem auth (AP-05)       | src/AppManager.js:80-129  |
| 6   | HIGH       | Registros órfãos no delete (sem cascade) (AP-08) | src/AppManager.js:131-137 |
| 7   | MEDIUM     | N+1 no relatório financeiro (AP-07)              | src/AppManager.js:83-128  |
| 8   | MEDIUM     | Callback hell no checkout (AP-13)                | src/AppManager.js:37-77   |
| 9   | MEDIUM     | Estado global mutável (AP-10)                    | src/utils.js:9-15         |
| 10  | LOW        | Número de cartão logado (PCI) (AP-12)            | src/AppManager.js:45      |
| 11  | LOW        | Nomes crípticos + magic number (AP-17/AP-14)     | src/AppManager.js:29-46   |

## Detalhamento

#### 1. Credenciais hardcoded — CRITICAL (AP-01)

- **Local:** src/utils.js:1-7
- **Descrição:** `config` traz senha de banco, chave de gateway de produção (`pk_live_...`) e SMTP no código.
- **Impacto:** exposição de credenciais de produção a qualquer um com acesso ao repositório/histórico.
- **Correção:** T-01 — carregar de variável de ambiente; rotacionar a chave exposta.

#### 2. God Object — CRITICAL (AP-04)

- **Local:** src/AppManager.js:4-141
- **Descrição:** uma classe faz init de DB, rotas, checkout, pagamento, relatório e delete.
- **Impacto:** acoplamento máximo; impossível testar isolado; qualquer mudança mexe em tudo.
- **Correção:** T-04 — separar em models (repositories), services, controllers e routes.

#### 3. Crypto quebrada — CRITICAL (AP-03)

- **Local:** src/utils.js:17-23; src/AppManager.js:68
- **Descrição:** `badCrypto` faz base64 (reversível), não hash; senha default `123456`.
- **Impacto:** senhas praticamente em texto claro.
- **Correção:** T-03 — `bcrypt`; sem senha default.

#### 4. Lógica de negócio no route handler — HIGH (AP-06)

- **Local:** src/AppManager.js:28-78
- **Descrição:** `/api/checkout` valida, cria usuário, aprova pagamento e matricula inline.
- **Impacto:** regra não reutilizável; impossível testar sem subir o servidor.
- **Correção:** T-06 — extrair para `CheckoutService`.

#### 5. Endpoint admin sem auth — HIGH (AP-05)

- **Local:** src/AppManager.js:80-129
- **Descrição:** `/api/admin/financial-report` expõe dados financeiros sem autenticação.
- **Impacto:** vazamento de dados financeiros e de clientes.
- **Correção:** T-05 — middleware de auth + papel admin.

#### 6. Registros órfãos no delete — HIGH (AP-08)

- **Local:** src/AppManager.js:131-137
- **Descrição:** deletar usuário deixa enrollments/payments órfãos; erro silenciado.
- **Impacto:** corrupção referencial; relatório financeiro incorreto.
- **Correção:** FK com cascade ou soft-delete; tratar o erro.

#### 7. N+1 Query — MEDIUM (AP-07)

- **Local:** src/AppManager.js:83-128
- **Descrição:** por curso e por matrícula, novas queries (`1 + C + C*E*2`).
- **Impacto:** degradação severa em escala.
- **Correção:** T-07 — JOIN único.

#### 8. Callback hell — MEDIUM (AP-13)

- **Local:** src/AppManager.js:37-77
- **Descrição:** checkout com 5 níveis de callbacks aninhados.
- **Impacto:** ilegível; rastreio de erro difícil.
- **Correção:** async/await com API promisificada.

#### 9. Estado global mutável — MEDIUM (AP-10)

- **Local:** src/utils.js:9-15
- **Descrição:** `globalCache`/`totalRevenue` exportados e mutados sem TTL nem thread-safety.
- **Impacto:** inconsistência em cluster; possível vazamento de memória.
- **Correção:** T-09 — cache adequado; agregar sob demanda.

#### 10. Número de cartão logado — LOW (AP-12)

- **Local:** src/AppManager.js:45
- **Descrição:** `console.log` imprime o número do cartão e a chave do gateway.
- **Impacto:** violação PCI-DSS.
- **Correção:** nunca logar PAN; mascarar; remover a chave do log.

#### 11. Nomes crípticos e magic number — LOW (AP-17/AP-14)

- **Local:** src/AppManager.js:29-46
- **Descrição:** variáveis `u`, `e`, `p`, `cc`; aprovação por `cc.startsWith("4")` sem constante.
- **Impacto:** baixa legibilidade; regra implícita.
- **Correção:** nomes de domínio; constante nomeada.

## Gate — Fase 3

Critérios atingidos (11 achados; CRITICAL/HIGH presentes). A Fase 3 reestrutura para MVC e valida boot + endpoints.
