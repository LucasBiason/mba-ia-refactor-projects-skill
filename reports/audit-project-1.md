# Relatório de Auditoria — code-smells-project

Saída das Fases 1 e 2 da skill `refactor-arch`. Este relatório não modifica nada; aguarda aprovação para a Fase 3.

## Fase 1 — Análise

| Atributo    | Valor                                                                                                                                  |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Linguagem   | Python                                                                                                                                 |
| Framework   | Flask (+ flask-cors)                                                                                                                   |
| Banco       | SQLite (`sqlite3`, sem ORM)                                                                                                            |
| Domínio     | API de e-commerce (produtos, usuários, login, pedidos, relatório de vendas)                                                            |
| Arquitetura | Monolito de 4 arquivos (`app.py`, `controllers.py`, `models.py`, `database.py`); sem camada de serviço; SQL cru; sem autenticação real |
| Arquivos    | 4 analisados (~780 linhas)                                                                                                             |
| Tabelas     | produtos, usuarios, pedidos, itens_pedido                                                                                              |

## Fase 2 — Auditoria

**11 achados** — CRITICAL: 5 · HIGH: 2 · MEDIUM: 2 · LOW: 2.

| #   | Severidade | Anti-pattern                                  | Local                        |
| --- | ---------- | --------------------------------------------- | ---------------------------- |
| 1   | CRITICAL   | SQL Injection generalizado (AP-02)            | models.py (vários)           |
| 2   | CRITICAL   | Endpoint de SQL arbitrário sem auth (AP-05)   | app.py:59-78                 |
| 3   | CRITICAL   | Credencial hardcoded exposta (AP-01)          | app.py:7; controllers.py:289 |
| 4   | CRITICAL   | Endpoint destrutivo sem auth (AP-05)          | app.py:47-57                 |
| 5   | CRITICAL   | Senhas em plaintext (AP-03)                   | database.py:75-83            |
| 6   | HIGH       | N+1 na listagem de pedidos (AP-07)            | models.py:171-233            |
| 7   | HIGH       | Lógica de negócio no controller/model (AP-06) | controllers.py:188-220       |
| 8   | MEDIUM     | Validação ausente/inconsistente (AP-11)       | controllers.py               |
| 9   | MEDIUM     | Conexão global thread-unsafe (AP-10)          | database.py:4-86             |
| 10  | LOW        | Magic numbers/strings (AP-14)                 | controllers.py; models.py    |
| 11  | LOW        | print como log + PII (AP-18)                  | controllers.py; app.py       |

### Detalhamento

#### 1. SQL Injection generalizado — CRITICAL (AP-02)

- **Local:** models.py:28, 48-49, 57-60, 68, 92, 109-110, 127-129, 279-296
- **Descrição:** todo acesso ao banco monta SQL por concatenação com input do request; `login_usuario` permite bypass de autenticação via `' OR '1'='1`.
- **Impacto:** comprometimento total do banco (leitura/escrita/bypass) por um request malicioso.
- **Correção:** T-02 — queries parametrizadas (`?`) ou ORM.

#### 2. Endpoint de SQL arbitrário sem autenticação — CRITICAL (AP-05)

- **Local:** app.py:59-78
- **Descrição:** `POST /admin/query` executa SQL recebido no corpo do request, sem autenticação.
- **Impacto:** equivale a uma shell remota sobre o banco, para qualquer cliente anônimo.
- **Correção:** T-05 — remover o endpoint ou exigir auth + papel admin; nunca executar SQL arbitrário.

#### 3. Credencial hardcoded e exposta em resposta — CRITICAL (AP-01)

- **Local:** app.py:7; controllers.py:289
- **Descrição:** `SECRET_KEY` literal no código e devolvida no JSON de `GET /health`.
- **Impacto:** qualquer chamada a `/health` entrega a chave de sessão da aplicação.
- **Correção:** T-01 — mover para módulo de config lendo de variável de ambiente; nunca retornar segredo.

#### 4. Endpoint destrutivo sem autenticação — CRITICAL (AP-05)

- **Local:** app.py:47-57
- **Descrição:** `POST /admin/reset-db` apaga todas as tabelas, sem autenticação nem confirmação.
- **Impacto:** destruição total dos dados por um request anônimo.
- **Correção:** T-05 — proteger com auth de admin + confirmação + desabilitar em produção.

#### 5. Senhas em plaintext — CRITICAL (AP-03)

- **Local:** database.py:75-83; models.py:83, 99, 109-110
- **Descrição:** senhas são semeadas, comparadas e serializadas em texto puro (sem hash).
- **Impacto:** vazamento total de credenciais a qualquer leitura do banco ou da API (`GET /usuarios`).
- **Correção:** T-03 — hash forte (bcrypt/argon2); remover `senha` das respostas.

#### 6. N+1 Query na listagem de pedidos — HIGH (AP-07)

- **Local:** models.py:171-233
- **Descrição:** cursors aninhados — por pedido consulta os itens; por item consulta o produto.
- **Impacto:** degradação exponencial (1 + N + N×M queries); endpoint inviável em volume real.
- **Correção:** T-07 — JOIN único com agrupamento, ou eager loading via ORM.

#### 7. Lógica de negócio no controller/model — HIGH (AP-06)

- **Local:** controllers.py:188-220; models.py:133-168, 235-273
- **Descrição:** cálculo de total, desconto, estoque e notificação fora de uma camada de serviço.
- **Impacto:** impossível testar em isolamento; regra espalhada entre controller e model.
- **Correção:** T-06 — extrair para Services (ex.: PedidoService, ProdutoService, NotificacaoService).

#### 8. Validação de entrada ausente/inconsistente — MEDIUM (AP-11)

- **Local:** controllers.py:64-96, 111-126, 146-186
- **Descrição:** sem null-check de `request.get_json()`; categoria validada em criar mas não em atualizar; `float()` sem tratar erro.
- **Impacto:** retorna 500 em vez de 400; regras divergentes para o mesmo campo.
- **Correção:** T-12 — schema de validação na fronteira (marshmallow/pydantic).

#### 9. Conexão global mutável thread-unsafe — MEDIUM (AP-10)

- **Local:** database.py:4-86
- **Descrição:** singleton de conexão com `check_same_thread=False` compartilhado entre requests/threads.
- **Impacto:** condições de corrida sob concorrência; impossível mockar em teste.
- **Correção:** T-09 — conexão por request (`flask.g` + teardown) ou pool via ORM.

#### 10. Magic numbers e strings duplicados — LOW (AP-14)

- **Local:** controllers.py:52, 242; models.py:256-259; app.py:88
- **Descrição:** categorias, status de pedido e limiares de desconto como literais espalhados; lista de categorias duplicada.
- **Impacto:** manutenção frágil; a duplicação já gerou inconsistência real.
- **Correção:** T-11 — constantes nomeadas / Enum.

#### 11. print como logging e PII em log — LOW (AP-18)

- **Local:** controllers.py:8, 11, 57, 161, 179; app.py:83-86
- **Descrição:** `print()` como log, sem níveis; loga e-mail em cadastro/login.
- **Impacto:** zero observabilidade estruturada; dado pessoal em stdout; facilita enumeração de usuários.
- **Correção:** logger estruturado com níveis; não logar PII.

## Gate — Fase 3

Todos os critérios da Fase 2 foram atingidos: 11 achados (mínimo 5) com CRITICAL/HIGH presentes.
A Fase 3 (reestruturar para MVC em `tests-e2e/outputs/code-smells-project` e validar boot + endpoints)
só ocorre após aprovação. Responda **sim** para prosseguir.
