# Spec — F03: Guidelines de Arquitetura MVC

**Feature:** F03 · **provides:** regras das camadas MVC + config + error handling + entry point · **consumes:** —

## Contexto

A Fase 3 precisa de um alvo claro de "para onde refatorar". As guidelines (`references/04-mvc-guidelines.md`)
definem as camadas MVC + serviço de forma agnóstica, com a regra de ouro de **preservar o comportamento dos endpoints**.

## Usuários

A skill na Fase 3 (decide a estrutura-alvo) e o playbook F05 (cada transformação aponta para uma regra daqui).

## Cenários

### Cenário 1: Onde colocar a lógica de negócio

- **Given** uma rota que calcula total, aplica desconto e envia notificação (lógica no próprio handler)
- **When** a Fase 3 consulta as guidelines para decidir a estrutura-alvo
- **Then** as guidelines colocam essa lógica na camada **Services**, e a rota fica apenas com "receber request → chamar o serviço → responder"

### Cenário 2: Onde colocar configuração e segredos

- **Given** um `SECRET_KEY` (ou senha) hardcoded no código
- **When** a Fase 3 consulta as guidelines
- **Then** as guidelines prescrevem um módulo de **Config** único que lê de variável de ambiente, sem nenhum segredo no código

### Cenário 3: Como quebrar uma God Class

- **Given** uma classe que concentra acesso a banco + roteamento + regras de negócio
- **When** a Fase 3 consulta as guidelines
- **Then** as guidelines prescrevem separar em **Models** (dados), **Services** (negócio), **Controllers** (fluxo) e **Routes/Views** (HTTP), com um **entry point** (composition root) ligando as camadas

## Critérios de Aceite

- [ ] Define Models, Views/Routes, Controllers, Services, Config, Error handling e Entry point.
- [ ] Apresenta uma estrutura-alvo agnóstica de linguagem.
- [ ] Inclui a regra de ouro (preservar comportamento; não inventar funcionalidade).

## Fora de Escopo

- Exemplos de código de transformação (isso é o playbook — F05).
