# Catálogo de Anti-Patterns

Catálogo agnóstico de tecnologia. Cada item tem um **sinal de detecção acionável** (o que procurar no
código, não "código ruim") e o alvo de refatoração (ver `05-refactor-playbook.md`). Severidades em
`04-mvc-guidelines.md`. Use os IDs (AP-NN) nos relatórios.

**Confirmar vs. detectar.** O sinal aponta um **candidato**; antes de marcar o finding, **confirme** que
é real no contexto e **rebaixe/descarte** ocorrências em código de teste/fixture (senha fake num fixture
não é CRITICAL de produção — ver AST08 no `SECURITY.md`). A tag **CWE** aparece nos itens com equivalente
de segurança/correção; itens puramente arquiteturais ou de manutenção mapeiam a SOLID/Fowler, não a CWE.

## CRITICAL

- **AP-01 — Hardcoded Credentials / Secrets (CWE-798).** Sinal: literal de senha, token ou chave em
  código/config (`SECRET_KEY = "..."`, `pk_live_...`, senha SMTP); ou segredo devolvido numa resposta de API. → módulo de config + variável de ambiente.
- **AP-02 — SQL Injection (CWE-89).** Sinal: SQL montado por concatenação/format/f-string com dado do
  request (`"... WHERE id=" + id`, `f"...{email}..."`, template string com `${q}`). → query parametrizada / ORM.
- **AP-03 — Insecure Password Storage (CWE-916).** Sinal: senha em plaintext, base64, ou hash sem salt
  (MD5/SHA1); senha comparada em SQL ou serializada em resposta. → hash forte (bcrypt/argon2/scrypt).
- **AP-04 — God Class / God Module (SRP).** Sinal: uma classe/arquivo/função concentra DB + roteamento +
  negócio + serialização de vários domínios; arquivo muito longo fazendo tudo. → separar em camadas MVC.
- **AP-05 — Missing Authentication / Broken Access Control (CWE-862).** Sinal: endpoint admin/destrutivo/financeiro
  sem middleware/decorator de auth; token falso/previsível; sem checagem de papel. → auth + autorização por papel.

## HIGH

- **AP-06 — Business Logic in Controller/Route (SRP).** Sinal: cálculo, regra de pagamento, orquestração
  ou acesso a dados dentro do handler de rota/controller. → extrair para camada de serviço.
- **AP-07 — N+1 Query.** Sinal: query dentro de loop; lookup por item (`get(id)` em `for`); relação lazy
  acessada em loop. → JOIN único / eager loading (joinedload, selectinload, include).
- **AP-08 — Missing Referential Integrity (CWE-1250).** Sinal: delete deixa registros órfãos; sem
  FK/cascade; erro de DB silenciado no delete. → FK com cascade ou soft-delete; tratar erro.

## MEDIUM

- **AP-09 — Deprecated API Usage (CWE-477).** Sinal: uso de API marcada como obsoleta/removida na major
  atual do framework — ex.: SQLAlchemy `Model.query.get(pk)` (→ `db.session.get(Model, pk)`); Flask
  `@app.before_first_request`; body-parser legado no Express; `datetime.utcnow()`. → equivalente moderno.
- **AP-10 — Global Mutable State (CWE-362).** Sinal: variável mutável em nível de módulo (cache/contador/conexão)
  compartilhada entre requests; insegura por thread/worker. → estado por request / cache com TTL.
- **AP-11 — Missing / Inconsistent Input Validation (CWE-20).** Sinal: sem schema; `get_json()` sem
  null-check; mesmo campo validado de formas diferentes; cast (`float()`) sem tratamento. → schema na fronteira.
- **AP-12 — Sensitive Data Exposure (CWE-200).** Sinal: hash de senha, PAN de cartão ou segredo em resposta ou log. → remover do payload/log; mascarar.
- **AP-13 — Callback Hell.** Sinal: ≥3 callbacks aninhados (pirâmide da perdição) em fluxo assíncrono. → async/await + repositórios.

## LOW

- **AP-14 — Magic Numbers / Strings.** Sinal: literais de domínio sem nome (listas de status, limiares, porta). → constantes nomeadas / Enum.
- **AP-15 — Bare Except / Silent Errors (CWE-396).** Sinal: `except:` nu / `catch` vazio engolindo o erro. → exceção tipada + handler centralizado.
- **AP-16 — Dead Code / Unused Abstraction (CWE-561).** Sinal: função/serviço/validador definido e nunca chamado. → ligar a abstração ou remover.
- **AP-17 — Poor / Cryptic Naming.** Sinal: variáveis de 1 letra para conceitos de domínio (`u`, `cc`). → nomes descritivos.
- **AP-18 — print / console Logging.** Sinal: `print()`/`console.log` como log; sem níveis. → logger estruturado com níveis.

## Code smells de manutenibilidade (Fowler)

Complemento baseado em _Refactoring_ (Martin Fowler). Focam legibilidade e evolução; severidade típica
MEDIUM/LOW; mapeiam a smells de design, não a CWE.

- **AP-19 — Duplicated Code** (MEDIUM). Sinal: mesma lógica/estrutura repetida em ≥ 2 lugares (validação, query ou cálculo copiados). → Extract Function e reutilizar; subir para uma camada comum.
- **AP-20 — Long Method / Long Function** (LOW). Sinal: função longa com muitas responsabilidades e níveis de indentação. → Extract Function; nomear cada parte.
- **AP-21 — Large Class** (MEDIUM). Sinal: classe/módulo com campos e responsabilidades demais (distinta da God Class — aqui é "grande", não necessariamente misturando camadas). → Extract Class por responsabilidade.
- **AP-22 — Feature Envy** (LOW). Sinal: método que usa mais os dados de OUTRO objeto do que os próprios. → Move Method para junto dos dados.
- **AP-23 — Data Clumps** (LOW). Sinal: o mesmo grupo de campos/parâmetros anda junto em vários lugares. → Extract Class / Parameter Object.
- **AP-24 — Primitive Obsession** (LOW). Sinal: primitivos no lugar de tipos de domínio (string para status, e-mail, dinheiro). → Value Object / Enum.
- **AP-25 — Long Parameter List** (LOW). Sinal: função com parâmetros demais. → Introduce Parameter Object.
- **AP-26 — Divergent Change / Shotgun Surgery** (MEDIUM). Sinal: um módulo muda por muitos motivos (divergent) ou uma mudança força editar muitos arquivos (shotgun). → reorganizar por responsabilidade (SRP): juntar o que muda junto, separar o que muda por motivos diferentes.

## Nota de cobertura

O catálogo cobre **26 anti-patterns** com severidades distribuídas (CRITICAL → LOW) e inclui detecção de
**APIs deprecated** (AP-09) — bem acima do mínimo de 8. AP-01…AP-18 vêm da análise real dos 3 fixtures
(segurança, arquitetura, performance, qualidade) e trazem **tag CWE** quando há equivalente de segurança;
AP-19…AP-26 são code smells clássicos de Fowler (_Refactoring_), voltados a manutenibilidade.
