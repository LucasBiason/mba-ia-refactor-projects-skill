# Guidelines de Arquitetura MVC (alvo)

Regras agnósticas da arquitetura-alvo. Cada camada tem uma responsabilidade (SRP).

## Camadas e responsabilidades

- **Models (dados):** acesso a dados (repositórios / modelos ORM). Sem HTTP, sem regra de negócio. Um domínio por arquivo.
- **Views / Routes (HTTP):** recebe o request, valida na fronteira, chama controller/serviço, serializa a resposta. Sem SQL, sem regra de negócio.
- **Controllers (fluxo):** orquestra — recebe input validado, chama serviços, devolve resultado. Fino.
- **Services (negócio):** regras e casos de uso reutilizáveis (cálculo, política, orquestração). Sem HTTP.
- **Config:** módulo único; segredos via variável de ambiente; nada hardcoded.
- **Middlewares / Error handling:** tratamento de erro centralizado; respostas consistentes; sem `except:` nu.
- **Entry point (composition root):** cria o app e conecta as camadas (app factory). Mínimo e claro.
- **Validation:** schema na fronteira (pydantic / marshmallow / joi / zod), reutilizável.

## Estrutura-alvo (exemplo — adapte à stack)

```
src/ (ou raiz do projeto)
├── config/        # settings + env (sem segredo hardcoded)
├── models/        # acesso a dados / ORM (1 por domínio)
├── services/      # regras de negócio
├── controllers/   # orquestração por domínio
├── routes/        # endpoints HTTP -> controller   (views)
├── middlewares/   # auth, error handler
└── app entry      # composition root (app.py / index.js)
```

## SOLID aplicado

- **SRP:** cada camada/arquivo tem uma única responsabilidade.
- **DIP:** controllers/serviços dependem de abstrações (repositório injetado), não de detalhes.
- Sem estado global mutável; dependências passadas explicitamente.

## Regra de ouro da refatoração

Preservar o **comportamento observável** (mesmos endpoints, mesmas respostas). Refatorar a estrutura,
não inventar funcionalidade. Sempre validar com **boot + chamada de endpoints** após mudar.
