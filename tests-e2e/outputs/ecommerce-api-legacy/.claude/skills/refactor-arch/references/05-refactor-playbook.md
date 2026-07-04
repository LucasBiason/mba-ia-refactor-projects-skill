# Playbook de Refatoração

Cada transformação mapeia um **anti-pattern** (catálogo) a uma **regra MVC** (guidelines), com
exemplo antes/depois. Aplique só as que o relatório da Fase 2 apontou. Preserve o comportamento.

## T-01 — Secret hardcoded → config + env (AP-01 → Config)

```diff
- app.config["SECRET_KEY"] = "minha-chave-123"
+ # config/settings.py
+ SECRET_KEY = os.environ["SECRET_KEY"]   # .env (gitignored)
```

## T-02 — SQL Injection → query parametrizada / ORM (AP-02 → Models)

```diff
- cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
+ cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
+ # ou ORM: User.query.filter_by(email=email).first()
```

## T-03 — Senha insegura → hash forte (AP-03 → Models/Service)

```diff
- if pwd == row["senha"]:            # plaintext / md5
+ from werkzeug.security import generate_password_hash, check_password_hash
+ # cadastro: user.password = generate_password_hash(pwd)
+ if check_password_hash(user.password, pwd):
```

## T-04 — God Class → camadas (AP-04 → todas)

```
Antes:  AppManager  { initDb(); setupRoutes(); checkout(); report(); deleteUser() }
Depois: models/ (repositórios) + services/CheckoutService + controllers/ + routes/ + app entry
```

## T-05 — Endpoint sem auth → middleware + papel (AP-05 → Routes/middleware)

```diff
- @app.post("/admin/query")
- def q(): return db.execute(request.json["sql"])     # SQL arbitrário, sem auth
+ @app.post("/admin/...")
+ @requires_auth(role="admin")                          # remover SQL arbitrário
+ def handler(): ...
```

## T-06 — Lógica de negócio na rota → serviço (AP-06 → Services)

```diff
- @app.post("/checkout")
- def checkout(): # valida, cria user, aprova pagamento, matricula, audita (tudo inline)
+ def checkout(): dto = CheckoutSchema().load(request.json); return CheckoutService.execute(dto)
```

## T-07 — N+1 → JOIN / eager loading (AP-07 → Models)

```diff
- for p in pedidos: itens = q("SELECT * FROM itens WHERE pedido_id = " + p.id)
+ pedidos = (Pedido.query.options(selectinload(Pedido.itens)).all())   # 1 query
```

## T-08 — API deprecated → equivalente moderno (AP-09)

```diff
- user = User.query.get(user_id)        # removido na SQLAlchemy 2.0
+ user = db.session.get(User, user_id)
```

## T-09 — Estado global → escopo de request / cache real (AP-10 → infra)

```diff
- globalCache = {}                      # módulo, compartilhado entre requests
+ # cache com TTL injetado, ou conexão por request (flask.g / teardown)
```

## T-10 — Bare except → tipado + handler central (AP-15 → error handling)

```diff
- try: ...
- except: return "erro"
+ try: ...
+ except ValueError as e: raise BadRequest(str(e))
+ # @app.errorhandler(Exception) centraliza a resposta de erro
```

## T-11 — Magic numbers → constantes / Enum (AP-14)

```diff
- if total > 10000: desconto = 0.1
+ class DiscountTier(Enum): HIGH = (10_000, 0.10); ...
```

## T-12 — Validação ausente → schema na fronteira (AP-11 → Validation)

```diff
- email = (request.get_json() or {}).get("email", "")   # sem validação
+ data = UserSchema().load(request.get_json())            # 400 se inválido
```

## Prova de preservação e risco (obrigatório por transformação)

Toda transformação deve **preservar o comportamento observável**. Antes de dar a Fase 3 por concluída,
confirme cada uma com uma prova concreta (o endpoint/efeito que continua igual) e vigie o risco:

| T    | Prova de que não quebrou                                            | Risco a vigiar                                      |
| ---- | ------------------------------------------------------------------- | --------------------------------------------------- |
| T-01 | app sobe lendo o segredo do env; endpoint que o usa responde        | `.env` ausente → boot falha; garanta `.env.example` |
| T-02 | mesma busca retorna o mesmo registro; input com aspa/`;` não injeta | placeholder do driver certo (`?`/`%s`/`$1`)         |
| T-03 | login com senha correta passa; senha errada falha                   | migração de hashes antigos; login legado            |
| T-04 | todos os endpoints do God Object seguem respondendo                 | perder rota na fatia; teste rota a rota             |
| T-05 | rota protegida sem token → 401; com token → 200                     | quebrar acesso legítimo; cobrir os dois casos       |
| T-06 | mesmo payload de checkout gera o mesmo efeito                       | efeito colateral perdido (e-mail, auditoria)        |
| T-07 | listagem devolve os mesmos itens; nº de queries cai                 | eager loading mudando ordem/duplicando linhas       |
| T-08 | mesmo objeto retornado pela API moderna                             | semântica sutil (`get` vs `first`)                  |
| T-09 | valor correto entre requests concorrentes                           | corrida ao remover o global; teste concorrência     |
| T-10 | erro conhecido vira status certo (400/404)                          | mascarar exceção que era propagada de propósito     |
| T-11 | payload válido passa; inválido → 400                                | schema estrito demais rejeitando caso legítimo      |
| T-12 | igual a T-11 na fronteira do endpoint                               | duplicar validação já feita no serviço              |

> Mínimo de 8 transformações; acima há 12, cada uma rastreável a um AP-NN e a uma camada MVC.
