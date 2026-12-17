# Desafio — Skill de Auditoria e Refatoração Arquitetural (`refactor-arch`)

Fork de [devfullcycle/mba-ia-refactor-projects-skill](https://github.com/devfullcycle/mba-ia-refactor-projects-skill) com a skill `refactor-arch`, que analisa, audita e refatora projetos backend para MVC, e o resultado dela nos 3 projetos legados.

| O quê | Onde |
|---|---|
| Skill (original) | [`code-smells-project/.claude/skills/refactor-arch/`](code-smells-project/.claude/skills/refactor-arch/SKILL.md) |
| Cópias da skill | `ecommerce-api-legacy/.claude/skills/refactor-arch/` e `task-manager-api/.claude/skills/refactor-arch/` |
| Relatórios (saída das Fases 1 e 2) | [`reports/audit-project-1.md`](reports/audit-project-1.md), [`-2`](reports/audit-project-2.md), [`-3`](reports/audit-project-3.md) |
| Logs reais de boot e endpoints | [`reports/logs/`](reports/logs) |
| Smoke test de cada projeto | `<projeto>/scripts/smoke_test.sh` |

> **Como a skill foi executada (transparência).** A skill segue a convenção do Claude Code (`.claude/skills/refactor-arch/SKILL.md`, invocada com `claude "/refactor-arch"`). Nesta entrega, quem executou as 3 fases nos 3 projetos foi o agente de IA **Grok Bot**, rodando num ambiente Linux e seguindo o `SKILL.md` e as referências passo a passo, como faria o Claude Code: análise só de leitura, relatório no template, pausa para confirmação e, depois do "y", refatoração e validação. Nada foi rodado no Claude Code, no Gemini CLI nem no Codex. Os números de findings, os comandos e os logs abaixo vêm dessas execuções reais. Para reproduzir com a ferramenta oficial, veja a seção D.

---

## A) Análise Manual

Feita lendo o código **antes** de escrever a skill. Ela serviu para montar o catálogo de anti-patterns. O comportamento original foi registrado com o mesmo smoke test que depois validou a refatoração (`reports/logs/project-*-endpoints-before.log`).

### Projeto 1: code-smells-project (Python/Flask, e-commerce)

| # | Severidade | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | SQL Injection em praticamente todas as queries (concatenação de strings) | `models.py` (login 109-111, produtos, pedidos, busca 289-297) | Confirmado em runtime: `POST /login` com `x' OR '1'='1` devolveu **200 com o usuário Admin** (baseline, linha FAIL do log "before") |
| 2 | CRITICAL | `/admin/query` executa SQL arbitrário e `/admin/reset-db` apaga tudo, sem autenticação | `app.py:47-78` | Qualquer cliente anônimo destrói ou lê o banco inteiro |
| 3 | CRITICAL | `SECRET_KEY` hardcoded e devolvida no `/health` junto com `db_path` e `debug` | `app.py:7`, `controllers.py:284-289` | Segredo exposto no código e num endpoint público |
| 4 | CRITICAL | Senhas em texto puro, devolvidas em `GET /usuarios` | `database.py:75-79`, `models.py:83,99` | Vazamento de credenciais de todos os usuários |
| 5 | HIGH | Conexão SQLite global com `check_same_thread=False` | `database.py:4-10` | Estado global mutável compartilhado entre threads e requisições |
| 6 | HIGH | `criar_pedido` grava pedido, itens e estoque sem transação | `models.py:133-169` | Falha no meio deixa dados inconsistentes, e o estoque pode estourar |
| 7 | MEDIUM | N+1: 1 query por pedido e 1 por item | `models.py:171-233` | O custo cresce com pedidos × itens |
| 8 | MEDIUM | `try/except Exception` em todo handler devolvendo `str(e)` | `controllers.py` (16 blocos) | Erros internos vazam para o cliente, e o código se repete |
| 9 | LOW | `print` como log e simulando e-mail/SMS | `controllers.py:8-250` | Não há nível nem destino de log |
| 10 | LOW | Faixas de desconto como magic numbers | `models.py:256-262` | Regra de negócio escondida |

### Projeto 2: ecommerce-api-legacy (Node.js/Express, LMS com checkout)

| # | Severidade | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | Senha de banco e chave `pk_live_` do gateway hardcoded | `src/utils.js:1-7` | Credenciais de produção versionadas |
| 2 | CRITICAL | Log com o número completo do cartão e a chave do gateway | `src/AppManager.js:45` | Violação de PCI-DSS (aparece no boot log do baseline) |
| 3 | CRITICAL | God class `AppManager`: banco, schema, seed, rotas, pagamento e relatório juntos | `src/AppManager.js:4-139` | Não dá para testar nem trocar nenhuma parte |
| 4 | CRITICAL | Relatório financeiro e exclusão de usuário sem autenticação | `src/AppManager.js:80-137` | Dados financeiros abertos e exclusão anônima |
| 5 | HIGH | "Hash" `badCrypto` baseado em base64 truncado; senha padrão "123456" | `src/utils.js:17-23`, `AppManager.js:68` | Senhas recuperáveis |
| 6 | HIGH | Checkout sem transação; o delete de usuário deixa matrículas e pagamentos órfãos | `AppManager.js:50-62, 131-137` | Dados inconsistentes (o relatório mostra "Unknown") |
| 7 | MEDIUM | Callback hell de 6 níveis e contadores manuais | `AppManager.js:37-77, 83-127` | Fluxo frágil e difícil de manter |
| 8 | MEDIUM | N+1 no relatório (1 + C + 2M queries) | `AppManager.js:83-127` | Performance |
| 9 | LOW | Variáveis `u, e, p, cid, cc` e regra "cartão começa com 4" solta | `AppManager.js:29-33, 46` | Legibilidade |
| 10 | LOW | `totalRevenue` importado e nunca usado; `globalCache` global | `AppManager.js:2`, `utils.js:9-10` | Código morto e estado global |

### Projeto 3: task-manager-api (Python/Flask, Task Manager parcialmente em camadas)

| # | Severidade | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | `SECRET_KEY` e senha de SMTP hardcoded | `app.py:13`, `services/notification_service.py:7-10` | Segredos versionados |
| 2 | CRITICAL | `User.to_dict` devolve o hash da senha (MD5) em várias rotas | `models/user.py:16-25` | Hash sem salt exposto publicamente |
| 3 | CRITICAL | Token de login falso (`fake-jwt-token-<id>`) e role escolhida pelo cliente | `routes/user_routes.py:52,71,210` | Qualquer um vira admin |
| 4 | HIGH | MD5 sem salt para senhas | `models/user.py:27-32` | Senhas recuperáveis |
| 5 | HIGH | Rotas gordas (validação, queries e regra de atraso) e nenhuma camada de controller | `routes/*.py` | A organização em pastas esconde que não há separação de responsabilidades |
| 6 | MEDIUM | N+1 em `GET /tasks`, `/users`, `/categories` e no summary | `task_routes.py:42,51`; `report_routes.py:15-68` | Performance |
| 7 | MEDIUM | APIs deprecated: `datetime.utcnow()` (Python 3.12+) e `Query.get()` (SQLAlchemy 2.x) | 22 e 16 ocorrências | O seed já emitia `DeprecationWarning` no Python 3.13 |
| 8 | MEDIUM | Regra de "atrasada" duplicada em 6 lugares, apesar de `Task.is_overdue` existir | `routes/*.py` | DRY |
| 9 | LOW | Imports e dependências sem uso (marshmallow, requests) e helpers/service mortos | `utils/helpers.py`, `requirements.txt` | Código morto |
| 10 | LOW | Magic numbers de prioridade, título e senha | `task_routes.py`, `user_routes.py` | Legibilidade |

---

## B) Construção da Skill

### Estrutura

```
.claude/skills/refactor-arch/
├── SKILL.md                              # prompt: 3 fases, regras, formatos de saída e pausa obrigatória
├── references/
│   ├── 01-project-analysis.md            # Análise de projeto: heurísticas de linguagem, framework, banco, domínio e arquitetura
│   ├── 02-anti-patterns-catalog.md       # Catálogo: 20 anti-patterns com sinais de detecção e severidade
│   ├── 03-report-template.md             # Template do relatório da Fase 2 e regras de preenchimento
│   ├── 04-mvc-guidelines.md              # Guidelines MVC: camadas, regra de dependência, layouts por stack
│   ├── 05-refactoring-playbook.md        # Playbook: 12 transformações com código antes/depois (Python e JS)
│   └── 06-validation.md                  # Roteiro de validação da Fase 3 (baseline, boot, smoke, re-auditoria)
└── templates/smoke_lib.sh                # helper bash/curl usado no smoke test dos endpoints
```

### Decisões de design

- **O SKILL.md é o roteiro, e as referências são o conhecimento.** O `SKILL.md` só diz *o que* fazer em cada fase, *quando* ler cada referência e *qual* saída imprimir. O conteúdo de domínio fica nas referências, carregadas sob demanda (progressive disclosure), para o prompt principal continuar curto.
- **Fases com portões explícitos.** As Fases 1 e 2 são só de leitura. A Fase 2 termina com `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]` e a instrução de **parar** até receber "y". A Fase 3 só pode marcar ✓ no que foi executado e passou.
- **Evidência obrigatória.** Todo finding tem `arquivo:linha` conferido. O template exige Summary e Total coerentes e a seção "Deprecated APIs" mesmo quando vazia, o que evita relatório inventado.
- **Validação comportamental.** A Fase 3 começa com um *baseline* (o smoke test na versão original) e termina comparando com ele. Só se aceita diferença que corrige um finding de segurança, e ela precisa aparecer listada.

### Anti-patterns do catálogo e por quê

20 anti-patterns (o mínimo pedido era 8), distribuídos assim: **CRITICAL** (AP-01 segredos hardcoded, AP-02 SQL injection, AP-03 God class, AP-04 endpoint admin sem auth, AP-05 exposição de dados sensíveis), **HIGH** (AP-06 hash de senha fraco, AP-07 fat controller, AP-08 estado global, AP-09 acoplamento sem DI, AP-10 escrita sem transação), **MEDIUM** (AP-11 N+1, AP-12 duplicação, AP-13 validação ausente, AP-14 error handling espalhado, AP-15 callback hell, **AP-16 APIs deprecated** com tabela API → substituto para Python, SQLAlchemy, Flask, Node e Express, AP-17 debug inseguro) e **LOW** (AP-18 print como log, AP-19 código/dependência sem uso, AP-20 magic numbers/nomes). Cada um saiu de algo visto na análise manual de pelo menos um projeto ou é um sinal clássico de MVC/SOLID que a skill precisa reconhecer em outras stacks. Cada item tem **sinais concretos** (regex de grep, padrões de código) e não só uma descrição genérica.

### Como a skill ficou agnóstica de tecnologia

- As heurísticas da Fase 1 são tabelas sinal → stack (manifestos, imports, padrões de rota) que cobrem Python, Node, Go, Java, Ruby, PHP e C#.
- Os sinais do catálogo trazem exemplos em Python **e** JavaScript, com a instrução de traduzir o sinal para a sintaxe detectada.
- As guidelines MVC trazem **layouts por stack** e uma regra explícita para projetos que já têm camadas: preservar nomes que já seguem a convenção (`routes/` em vez de `views/`) e adicionar só o que falta.
- A validação usa só `bash` + `curl`, sem depender da stack.

### Desafios encontrados e como foram resolvidos

1. **Contrato vs. segurança.** Fechar SQL injection ou endpoints admin muda respostas. A regra da skill passou a ser "contrato preservado, exceto correções de segurança listadas em *Behavior changes*", validada contra o baseline.
2. **Projeto já organizado (P3).** A primeira ideia de layout (`views/`) brigava com a pasta `routes/` existente, então a guideline ganhou a seção "já em camadas".
3. **Node com uma única conexão SQLite.** Transações concorrentes na mesma conexão dariam `cannot start a transaction within a transaction`. O playbook e o código usam uma fila de transações.
4. **Porta 3000 ocupada no ambiente de validação** por outro processo que não era deste projeto. A config passou a respeitar `PORT`, e a validação do P2 rodou em `PORT=3100`.
5. **Smoke test com resposta "fantasma".** Uma falha de conexão reaproveitava o corpo da requisição anterior. O `smoke_lib.sh` passou a limpar o arquivo de resposta a cada chamada; foi a 2ª iteração da skill.

---

## C) Resultados

### Findings por projeto (relatórios da Fase 2)

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total | Deprecated |
|---|---|---|---|---|---|---|---|
| 1 code-smells-project | Python + Flask 3.1.1 | 5 | 4 | 5 | 3 | **17** | nenhuma encontrada |
| 2 ecommerce-api-legacy | Node.js + Express 4.18 | 4 | 5 | 5 | 3 | **17** | nenhuma encontrada |
| 3 task-manager-api | Python + Flask 3.0 / SQLAlchemy 2.x | 3 | 4 | 7 | 3 | **17** | `datetime.utcnow()`, `Query.get()` |

### Antes / depois da estrutura

**Projeto 1**
```
ANTES                          DEPOIS
app.py         (88 linhas)     app.py (composition root, create_app)
controllers.py (292)           config/settings.py
models.py      (314)           models/{database,produto_model,usuario_model,pedido_model,constants}.py
database.py    (86)            controllers/{produto,usuario,pedido,relatorio,sistema}_controller.py + validators.py
                               services/{desconto_service,notification_service}.py
                               views/{produto,usuario,pedido,relatorio,sistema}_routes.py
                               middlewares/{error_handler,auth}.py
                               scripts/smoke_test.sh, .env.example
```

**Projeto 2**
```
ANTES                          DEPOIS
src/app.js        (14)         src/app.js (composition root: injeta db, models, services, controllers)
src/AppManager.js (141)        src/config/index.js
src/utils.js      (25)         src/database/{connection,schema}.js   (Promises + transação em fila)
                               src/models/{user,course,enrollment,payment,auditLog,report}Model.js
                               src/services/{payment,cache}Service.js, passwordHasher.js (scrypt)
                               src/controllers/{checkout,report,user}Controller.js
                               src/routes/index.js
                               src/middlewares/{errorHandler,adminAuth}.js
                               scripts/smoke_test.sh, .env.example
```

**Projeto 3**
```
ANTES                                   DEPOIS
app.py (sem factory)                    app.py (create_app) + config/settings.py (dotenv)
models/{task,user,category}.py          models/ (+constants.py; to_dict sem senha; is_overdue único)
routes/{task,user,report}_routes.py     routes/ finos (+category_routes.py separado de reports)
  (validação + queries + regras)        controllers/{task,user,report,category}_controller.py + validators.py
services/notification_service.py (morto) services/notification_service.py (SMTP injetado, em uso) + auth_service.py
utils/helpers.py (código morto)         utils/helpers.py (só helpers puros) ; middlewares/error_handler.py
```

### Checklist de validação: Projeto 1 (code-smells-project)

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.1.1)
- [x] Domínio descrito corretamente (e-commerce: produtos, usuários, pedidos)
- [x] Número de arquivos condiz com a realidade (4 .py + requirements.txt, ~782 linhas)

**Fase 2 — Auditoria**
- [x] Relatório segue o template (`03-report-template.md`)
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (17)
- [x] Detecção de APIs deprecated incluída (seção presente; nenhuma encontrada para Flask 3.1.1/Python 3.13)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue MVC
- [x] Configuração extraída (`config/settings.py`, `.env.example`)
- [x] Models abstraem os dados (`models/*_model.py`, todo SQL parametrizado)
- [x] Views/Routes separadas (`views/*_routes.py`, Blueprints)
- [x] Controllers concentram o fluxo (`controllers/`)
- [x] Error handling centralizado (`middlewares/error_handler.py`)
- [x] Entry point claro (`app.py` com `create_app`; `python app.py` continua funcionando)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente (32/32 no smoke test)

### Checklist de validação: Projeto 2 (ecommerce-api-legacy)

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente (JavaScript/Node.js)
- [x] Framework detectado corretamente (Express 4.18)
- [x] Domínio descrito corretamente (LMS com checkout)
- [x] Número de arquivos condiz com a realidade (3 .js + package.json, ~192 linhas)

**Fase 2 — Auditoria**
- [x] Relatório segue o template
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (17)
- [x] Detecção de APIs deprecated incluída (nenhuma encontrada para Node 24/Express 4.18)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue MVC
- [x] Configuração extraída (`src/config/index.js`, `.env.example`)
- [x] Models criados (`src/models/`)
- [x] Views/Routes separadas (`src/routes/index.js`)
- [x] Controllers concentram o fluxo (`src/controllers/`)
- [x] Error handling centralizado (`src/middlewares/errorHandler.js` + `asyncHandler`)
- [x] Entry point claro (`src/app.js`; `npm start` continua funcionando)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente (11/11 no smoke test)

### Checklist de validação: Projeto 3 (task-manager-api)

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.0.0 + Flask-SQLAlchemy 3.1.1)
- [x] Domínio descrito corretamente (Task Manager)
- [x] Número de arquivos condiz com a realidade (15 .py + requirements.txt, ~1164 linhas)

**Fase 2 — Auditoria**
- [x] Relatório segue o template
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (17)
- [x] Detecção de APIs deprecated incluída (`datetime.utcnow()`, `Query.get()`)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue MVC (camadas existentes preservadas, controllers adicionados)
- [x] Configuração extraída (`config/settings.py` com python-dotenv, `.env.example`)
- [x] Models abstraem os dados (`models/`)
- [x] Views/Routes separadas (`routes/`, só HTTP)
- [x] Controllers concentram o fluxo (`controllers/`)
- [x] Error handling centralizado (`middlewares/error_handler.py`)
- [x] Entry point claro (`app.py` com `create_app`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente (35/35 no smoke test)

### Logs das aplicações rodando após a refatoração

Trechos copiados dos arquivos em `reports/logs/`, gerados nas execuções de 16/12/2026 (horário de Brasília, UTC-3). Os arquivos completos estão no repositório.

**Projeto 1: boot** (`reports/logs/project-1-boot.log`)
```
2026-12-16 22:10:53,927 WARNING config.settings: SECRET_KEY não definida; usando chave aleatória só para esta execução
2026-12-16 22:10:54,228 INFO app: Servidor iniciado em http://127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: off
2026-12-16 22:10:54,234 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-16 22:10:54,234 INFO werkzeug: Press CTRL+C to quit
```
**Projeto 1: endpoints** (`reports/logs/project-1-endpoints.log`)
```
PASS  GET / -> 200 | {"endpoints":{"health":"/health","login":"/login","pedidos":"/pedidos","produtos":"/produtos","relatorios":"/r
PASS  GET /health -> 200 | {"ambiente":"development","counts":{"pedidos":0,"produtos":10,"usuarios":3},"database":"connected","status":"o
PASS  GET /produtos -> 200 | {"dados":[{"ativo":1,"categoria":"informatica","criado_em":"2026-12-17 01:10:53","descricao":"Notebook potente
PASS  GET /produtos/busca?q=Mouse&preco_max=100 -> 200 | {"dados":[{"ativo":1,"categoria":"informatica","criado_em":"2026-12-17 01:10:53","descricao":"Mouse sem fio er
PASS  GET /produtos/1 -> 200 | {"dados":{"ativo":1,"categoria":"informatica","criado_em":"2026-12-17 01:10:53","descricao":"Notebook potente 
PASS  GET /produtos/9999 -> 404 | {"erro":"Produto n\u00e3o encontrado","sucesso":false}
PASS  POST /produtos -> 201 | {"dados":{"id":11},"mensagem":"Produto criado","sucesso":true}
PASS  POST /produtos -> 400 | {"erro":"Pre\u00e7o \u00e9 obrigat\u00f3rio"}
PASS  PUT /produtos/11 -> 200 | {"mensagem":"Produto atualizado","sucesso":true}
PASS  DELETE /produtos/11 -> 200 | {"mensagem":"Produto deletado","sucesso":true}
PASS  DELETE /produtos/11 -> 404 | {"erro":"Produto n\u00e3o encontrado"}
PASS  GET /usuarios -> 200 | {"dados":[{"criado_em":"2026-12-17 01:10:54","email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},{"
PASS  GET /usuarios/1 -> 200 | {"dados":{"criado_em":"2026-12-17 01:10:54","email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},"su
PASS  GET /usuarios/9999 -> 404 | {"erro":"Usu\u00e1rio n\u00e3o encontrado"}
PASS  POST /usuarios -> 201 | {"dados":{"id":4},"sucesso":true}
PASS  POST /usuarios -> 400 | {"erro":"Nome, email e senha s\u00e3o obrigat\u00f3rios"}
PASS  POST /login -> 200 | {"dados":{"email":"joao@email.com","id":2,"nome":"Jo\u00e3o Silva","tipo":"cliente"},"mensagem":"Login OK","su
PASS  POST /login -> 401 | {"erro":"Email ou senha inv\u00e1lidos","sucesso":false}
PASS  POST /login -> 401 | {"erro":"Email ou senha inv\u00e1lidos","sucesso":false}
PASS  POST /pedidos -> 201 | {"dados":{"pedido_id":1,"total":479.7},"mensagem":"Pedido criado com sucesso","sucesso":true}
PASS  POST /pedidos -> 400 | {"erro":"Produto 9999 n\u00e3o encontrado","sucesso":false}
PASS  POST /pedidos -> 400 | {"erro":"Pedido deve ter pelo menos 1 item"}
PASS  GET /pedidos -> 200 | {"dados":[{"criado_em":"2026-12-17 01:10:57","id":1,"itens":[{"preco_unitario":89.9,"produto_id":2,"produto_no
PASS  GET /pedidos/usuario/2 -> 200 | {"dados":[{"criado_em":"2026-12-17 01:10:57","id":1,"itens":[{"preco_unitario":89.9,"produto_id":2,"produto_no
PASS  PUT /pedidos/1/status -> 200 | {"mensagem":"Status atualizado","sucesso":true}
PASS  PUT /pedidos/1/status -> 400 | {"erro":"Status inv\u00e1lido"}
PASS  GET /relatorios/vendas -> 200 | {"dados":{"desconto_aplicavel":0,"faturamento_bruto":479.7,"faturamento_liquido":479.7,"pedidos_aprovados":1,"
PASS  POST /admin/query -> 403 | {"erro":"Acesso negado"}
PASS  POST /admin/query -> 200 | {"dados":[{"n":10}],"sucesso":true}
PASS  POST /admin/query -> 400 | {"erro":"Apenas uma consulta SELECT \u00e9 permitida"}
PASS  POST /admin/reset-db -> 403 | {"erro":"Acesso negado"}
PASS  POST /admin/reset-db -> 200 | {"mensagem":"Banco de dados resetado","sucesso":true}
----
Resultado: 32 passaram, 0 falharam
```

**Projeto 2: boot** (`reports/logs/project-2-boot.log`, `PORT=3100`)
```

> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js

LMS API rodando na porta 3100...
[payment] cartão final 4444 valor 497 -> PAID (gateway simulado)
[payment] cartão final 4444 valor 997 -> DENIED (gateway simulado)
[payment] cartão final 2222 valor 497 -> PAID (gateway simulado)
```
**Projeto 2: endpoints** (`reports/logs/project-2-endpoints.log`)
```
PASS  POST /api/checkout -> 200 | {"msg":"Sucesso","enrollment_id":2}
PASS  POST /api/checkout -> 400 | Pagamento recusado
PASS  POST /api/checkout -> 400 | Bad Request
PASS  POST /api/checkout -> 404 | Curso não encontrado
PASS  POST /api/checkout -> 200 | {"msg":"Sucesso","enrollment_id":3}
PASS  GET /api/admin/financial-report -> 403 | Acesso negado
PASS  GET /api/admin/financial-report -> 200 | [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker"
PASS  DELETE /api/users/1 -> 403 | Acesso negado
PASS  DELETE /api/users/1 -> 200 | Usuário deletado, junto com suas matrículas e pagamentos.
PASS  DELETE /api/users/9999 -> 404 | Usuário não encontrado
PASS  GET /api/admin/financial-report -> 200 | [{"course":"Clean Architecture","revenue":0,"students":[]},{"course":"Docker","revenue":497,"students":[{"stud
----
Resultado: 11 passaram, 0 falharam
```

**Projeto 3: boot** (`reports/logs/project-3-boot.log`, depois de `python seed.py`)
```
2026-12-16 22:17:36,306 WARNING config.settings: SECRET_KEY não definida; usando chave aleatória só para esta execução
2026-12-16 22:17:36,322 INFO app: Task Manager API em http://127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: off
2026-12-16 22:17:36,324 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-16 22:17:36,325 INFO werkzeug: Press CTRL+C to quit
```
**Projeto 3: endpoints** (`reports/logs/project-3-endpoints.log`)
```
PASS  GET / -> 200 | {"message":"Task Manager API","version":"1.0"}
PASS  GET /health -> 200 | {"status":"ok","timestamp":"2026-12-17 01:17:39.030736"}
PASS  GET /tasks -> 200 | [{"category_id":1,"category_name":"Backend","created_at":"2026-12-17 01:17:35.909961","description":"Adicionar
PASS  GET /tasks/1 -> 200 | {"category_id":1,"created_at":"2026-12-17 01:17:35.909961","description":"Adicionar autentica\u00e7\u00e3o rea
PASS  GET /tasks/9999 -> 404 | {"error":"Task n\u00e3o encontrada"}
PASS  POST /tasks -> 201 | {"category_id":1,"created_at":"2026-12-17 01:17:39.093976","description":"teste","due_date":"2030-01-31 00:00:
PASS  POST /tasks -> 400 | {"error":"T\u00edtulo muito curto"}
PASS  POST /tasks -> 400 | {"error":"Prioridade deve ser entre 1 e 5"}
PASS  POST /tasks -> 404 | {"error":"Usu\u00e1rio n\u00e3o encontrado"}
PASS  PUT /tasks/11 -> 200 | {"category_id":1,"created_at":"2026-12-17 01:17:39.093976","description":"teste","due_date":"2030-01-31 00:00:
PASS  PUT /tasks/11 -> 400 | {"error":"Status inv\u00e1lido"}
PASS  GET /tasks/search?q=login -> 200 | [{"category_id":2,"created_at":"2026-12-17 01:17:35.909966","description":"Tela de login responsiva","due_date
PASS  GET /tasks/search?status=pending&priority=1 -> 200 | [{"category_id":1,"created_at":"2026-12-17 01:17:35.909961","description":"Adicionar autentica\u00e7\u00e3o re
PASS  GET /tasks/stats -> 200 | {"cancelled":1,"completion_rate":9.09,"done":1,"in_progress":3,"overdue":2,"pending":6,"total":11}
PASS  DELETE /tasks/11 -> 200 | {"message":"Task deletada com sucesso"}
PASS  DELETE /tasks/11 -> 404 | {"error":"Task n\u00e3o encontrada"}
PASS  GET /users -> 200 | [{"active":true,"created_at":"2026-12-17 01:17:35.903642","email":"joao@email.com","id":1,"name":"Jo\u00e3o Si
PASS  GET /users/1 -> 200 | {"active":true,"created_at":"2026-12-17 01:17:35.903642","email":"joao@email.com","id":1,"name":"Jo\u00e3o Sil
PASS  GET /users/9999 -> 404 | {"error":"Usu\u00e1rio n\u00e3o encontrado"}
PASS  POST /users -> 201 | {"active":true,"created_at":"2026-12-17 01:17:39.379197","email":"ana@teste.com","id":4,"name":"Ana Teste","ro
PASS  POST /users -> 409 | {"error":"Email j\u00e1 cadastrado"}
PASS  POST /users -> 400 | {"error":"Email inv\u00e1lido"}
PASS  PUT /users/4 -> 200 | {"active":true,"created_at":"2026-12-17 01:17:39.379197","email":"ana@teste.com","id":4,"name":"Ana Atualizada
PASS  GET /users/1/tasks -> 200 | [{"created_at":"2026-12-17 01:17:35.909961","description":"Adicionar autentica\u00e7\u00e3o real com JWT","due
PASS  POST /login -> 200 | {"message":"Login realizado com sucesso","token":"eyJ1c2VyX2lkIjoxLCJyb2xlIjoiYWRtaW4ifQ.ayM4Mw.Z1AAgO9DKjfZWF
PASS  POST /login -> 401 | {"error":"Credenciais inv\u00e1lidas"}
PASS  DELETE /users/4 -> 200 | {"message":"Usu\u00e1rio deletado com sucesso"}
PASS  GET /reports/summary -> 200 | {"generated_at":"2026-12-17 01:17:39.684370","overdue":{"count":2,"tasks":[{"days_overdue":3,"due_date":"2026-
PASS  GET /reports/user/1 -> 200 | {"statistics":{"cancelled":0,"completion_rate":0.0,"done":0,"high_priority":2,"in_progress":0,"overdue":2,"pen
PASS  GET /reports/user/9999 -> 404 | {"error":"Usu\u00e1rio n\u00e3o encontrado"}
PASS  GET /categories -> 200 | [{"color":"#3498db","created_at":"2026-12-17 01:17:35.902187","description":"Tarefas de backend","id":1,"name"
PASS  POST /categories -> 201 | {"color":"#123456","created_at":"2026-12-17 01:17:39.741245","description":"Qualidade","id":5,"name":"QA"}
PASS  PUT /categories/5 -> 200 | {"color":"#123456","created_at":"2026-12-17 01:17:39.741245","description":"Qualidade","id":5,"name":"QA e Tes
PASS  DELETE /categories/5 -> 200 | {"message":"Categoria deletada"}
PASS  DELETE /categories/5 -> 404 | {"error":"Categoria n\u00e3o encontrada"}
----
Resultado: 35 passaram, 0 falharam
```

**Comparação com o baseline (código original, mesmo smoke test).** As únicas diferenças vêm de correções de segurança ou integridade.
```
# Projeto 1 — original (reports/logs/project-1-endpoints-before.log)
FAIL  POST /login -> 200 (esperado 401) | {  "dados": {    "email": "admin@loja.com",    "id": 1,    "nome": "Admin",    "tipo": "admin"  },  "mensagem"
Resultado: 28 passaram, 1 falharam
# Projeto 2 — original (reports/logs/project-2-endpoints-before.log)
FAIL  DELETE /api/users/9999 -> 200 (esperado 404) | Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.
Resultado: 8 passaram, 1 falharam
```
No projeto 1, o login por SQL injection passou de 200 para **401**. No projeto 2, excluir um usuário inexistente passou de 200 para **404**. O projeto 3 passou 35/35 tanto antes quanto depois.

### Mudanças de comportamento intencionais (correções de segurança)

| Projeto | Mudança |
|---|---|
| 1 | `/admin/reset-db` e `/admin/query` exigem `X-Admin-Token` (403 sem ele); `/admin/query` só aceita um SELECT. `GET /usuarios` não devolve mais `senha`. `/health` não devolve mais `secret_key`, `db_path` e `debug`. Login com SQL injection agora dá 401. Corpo JSON inválido agora dá 400 em vez de 500. |
| 2 | `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem `X-Admin-Token`. O delete remove também matrículas e pagamentos (mensagem atualizada) e responde 404 para usuário inexistente. O checkout recusado não cria mais usuário. Cartão e e-mail com formato inválido dão 400. O cartão não aparece mais no log (só os 4 últimos dígitos). |
| 3 | `password` (hash) saiu de todas as respostas. `token` do login passou a ser assinado (itsdangerous) em vez de `fake-jwt-token-<id>`. Hashes MD5 antigos migram para hash forte no primeiro login. `DELETE /categories/<id>` desassocia as tasks. Prioridade e corpo inválidos dão 400 em vez de 500. |

### Observações sobre o comportamento em stacks diferentes

- **Monolito Python (P1):** a skill fez a extração completa (T-01 a T-12). O ganho maior foi de segurança (SQL injection e admin aberto) e o fim do estado global.
- **Node/Express (P2):** a mesma skill, sem mudar nada, reconheceu a God class e o callback hell (AP-15, que não existe nos projetos Python) e aplicou promisificação, transação e DI via composition root.
- **Python já em camadas (P3):** a skill classificou a arquitetura como "Camadas parciais", manteve `routes/`, `models/`, `services/` e `utils/`, adicionou o que faltava (controllers, config, middlewares) e foi a única execução que encontrou APIs deprecated, confirmadas pelo `DeprecationWarning` do seed original. Depois da refatoração, `python -W error::DeprecationWarning seed.py` roda sem erro.
- **Fica como recomendação (fora do escopo da Fase 3, porque mudaria o contrato de todos os clientes):** autenticação/autorização de verdade nas rotas de usuários do P3 (o token agora é assinado, mas as rotas ainda não exigem esse token) e conferência de senha quando um e-mail já cadastrado faz checkout no P2.

---

## D) Como Executar

### Pré-requisitos

- **Claude Code** instalado e autenticado (`npm install -g @anthropic-ai/claude-code`; depois `claude` para fazer login). A skill está no caminho padrão `.claude/skills/refactor-arch/` de cada projeto.
- Python 3.12+ (validado com 3.13.5) e Node.js 18+ (validado com 24.22.3), `bash` e `curl` para a validação.

### Executar a skill em cada projeto

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"
# Fase 1 imprime o resumo; Fase 2 imprime o relatório e pergunta: Proceed with refactoring (Phase 3)? [y/n]
# responda "y" para refatorar e validar

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Para gravar o relatório, peça junto, por exemplo: `claude "/refactor-arch e salve o relatório da Fase 2 em ../reports/audit-project-1.md"`.
Como o código desta branch já está refatorado, rodar a skill de novo audita a versão nova. Para ver a skill agindo no código legado, rode-a num checkout do commit inicial (`git checkout 6d1ce62 -- <projeto>`), copiando antes a pasta `.claude/`.

### Validar a refatoração

```bash
# Projeto 1 (Flask)
cd code-smells-project
python -m venv .venv && .venv/bin/pip install -r requirements.txt
ADMIN_TOKEN=um-token-local .venv/bin/python app.py &          # sobe em 127.0.0.1:5000
ADMIN_TOKEN=um-token-local bash scripts/smoke_test.sh          # espera "Resultado: 32 passaram, 0 falharam"
kill %1 && rm -f loja.db

# Projeto 2 (Express)
cd ../ecommerce-api-legacy
npm install
PORT=3000 ADMIN_TOKEN=um-token-local npm start &
BASE_URL=http://127.0.0.1:3000 ADMIN_TOKEN=um-token-local bash scripts/smoke_test.sh   # "11 passaram, 0 falharam"
kill %1

# Projeto 3 (Flask + SQLAlchemy)
cd ../task-manager-api
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python seed.py
.venv/bin/python app.py &
bash scripts/smoke_test.sh                                     # "35 passaram, 0 falharam"
kill %1
```

O smoke test sai com código diferente de zero se qualquer endpoint responder um status inesperado. Em todos os projetos, `SECRET_KEY` e `ADMIN_TOKEN` vêm do ambiente (ver `.env.example`); nenhum valor real foi versionado.
