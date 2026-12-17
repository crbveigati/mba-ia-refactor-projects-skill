# Audit — Projeto 3: task-manager-api

> Saída das Fases 1 e 2 da skill `refactor-arch` (cópia em `task-manager-api/.claude/skills/refactor-arch/`) executada em 2026-12-16.
> Execução: agente Grok Bot seguindo o `SKILL.md` passo a passo (ver README, seção "Como a skill foi executada").

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (versão não declarada; validado com Python 3.13.5)
Framework:     Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x resolvido no ambiente)
Dependencies:  flask-cors 4.0.0, marshmallow 3.20.1, requests 2.31.0, python-dotenv 1.0.0
               (marshmallow, requests e python-dotenv declarados e nunca importados)
Domain:        Task Manager API (tarefas com status/prioridade/prazo/tags, usuários, categorias, relatórios)
Architecture:  Camadas parciais — models/, routes/ (Blueprints), services/, utils/ existem, mas as rotas
               fazem validação, queries, regra de "atraso" e serialização; sem controllers, sem config,
               sem error handler; service de notificação e helpers mortos
Source files:  16 files analyzed (15 .py + requirements.txt) (~1164 lines)
DB tables:     users, tasks, categories (SQLite tasks.db via SQLAlchemy; create_all no import do app; seed.py)
Entry point:   app.py (app.run porta 5000)
Endpoints:     22 endpoints — /, /health, /tasks (GET, POST), /tasks/<id> (GET, PUT, DELETE), /tasks/search,
               /tasks/stats, /users (GET, POST), /users/<id> (GET, PUT, DELETE), /users/<id>/tasks, /login,
               /reports/summary, /reports/user/<id>, /categories (GET, POST), /categories/<id> (PUT, DELETE)
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
Files:   16 analyzed | ~1164 lines of code
Date:    2026-12-16

## Summary
CRITICAL: 3 | HIGH: 4 | MEDIUM: 7 | LOW: 3

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: app.py:13, services/notification_service.py:7-10
Description: SECRET_KEY 'super-secret-key-123' fixa no app.py; NotificationService guarda host, usuário 'taskmanager@gmail.com' e senha 'senha123' do SMTP no código.
Impact: Segredos versionados; impossível trocar por ambiente sem editar código.
Recommendation: T-01 — config/settings.py com python-dotenv/env vars; .env.example.

### [CRITICAL] Endpoints destrutivos sem autenticação real (AP-04)
File: routes/user_routes.py:42-90, 92-132, 134-151, 207-211
Description: Qualquer cliente cria usuário com role 'admin' (role vem do payload, linhas 52 e 71), altera role/active de qualquer usuário e apaga usuários e suas tasks; o login devolve o token falso 'fake-jwt-token-' + id, que não é verificado em lugar nenhum.
Impact: Escalada de privilégio e destruição de dados por qualquer pessoa.
Recommendation: T-10 — token assinado com SECRET_KEY e verificação nas rotas sensíveis.

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: models/user.py:16-25; routes/user_routes.py:33, 85, 129, 209
Description: User.to_dict inclui o campo password (hash MD5), devolvido por GET /users/<id>, POST /users, PUT /users/<id> e POST /login.
Impact: Hash MD5 sem salt exposto publicamente, quebrável em segundos com rainbow tables.
Recommendation: T-10 — to_dict sem password.

### [HIGH] Armazenamento de senha inseguro (AP-06)
File: models/user.py:27-32, seed.py:19, 26, 33
Description: set_password/check_password usam hashlib.md5 sem salt; o seed usa senhas '1234', 'abcd', 'pass'.
Impact: Senhas recuperáveis em caso de vazamento do banco.
Recommendation: T-11 — werkzeug.security com migração transparente dos hashes MD5 no login.

### [HIGH] Regra de negócio nas rotas, sem controllers (AP-07)
File: routes/task_routes.py:85-154, 156-223; routes/user_routes.py:42-90; routes/report_routes.py:12-101, 103-155
Description: As rotas fazem validação campo a campo, consultas, cálculo de atraso, estatísticas e montagem manual das respostas; não existe camada de controller.
Impact: Blueprints de 200–300 linhas, regras impossíveis de reutilizar ou testar sem HTTP.
Recommendation: T-05, T-08 — controllers por recurso e rotas finas.

### [HIGH] Acoplamento forte sem injeção de dependência (AP-09)
File: app.py:9-31, seed.py:2, services/notification_service.py:5-20
Description: Sem application factory: o app e o create_all são executados no import; seed.py importa o app global; NotificationService abre smtplib.SMTP com host fixo dentro do método.
Impact: Impossível criar um app de teste com outro banco ou trocar o SMTP sem editar código.
Recommendation: T-07 — create_app(config) e serviço configurado na factory.

### [HIGH] Integridade referencial na exclusão (AP-10)
File: routes/report_routes.py:211-223
Description: DELETE /categories/<id> apaga a categoria e deixa as tasks apontando para um category_id inexistente (o SQLite não aplica a FK).
Impact: Dados inconsistentes (tasks com categoria fantasma).
Recommendation: T-04 — desassociar as tasks na mesma transação antes de excluir.

### [MEDIUM] Queries N+1 (AP-11)
File: routes/task_routes.py:14-59; routes/user_routes.py:12-24; routes/report_routes.py:15-28, 53-68, 159-164
Description: GET /tasks faz 2 queries por task (User.query.get e Category.query.get); GET /users lê u.tasks (lazy) por usuário; o summary faz 12 counts separados mais 1 query por usuário; GET /categories faz 1 count por categoria.
Impact: O número de queries cresce linearmente com os registros.
Recommendation: T-04 — joinedload e agregações com GROUP BY.

### [MEDIUM] Lógica duplicada (AP-12)
File: routes/task_routes.py:17-39, 71-80, 283-287; routes/user_routes.py:61, 106, 171-180; routes/report_routes.py:33-37, 132-135; models/task.py:38-60
Description: A regra de "atrasada" é reimplementada em 6 lugares apesar de Task.is_overdue existir; a serialização de task é copiada fora de Task.to_dict; a regex de e-mail se repete.
Impact: Divergência certa ao mudar a regra.
Recommendation: T-02/T-06 — usar Task.is_overdue/to_dict e validators únicos.

### [MEDIUM] Validação de entrada ausente ou inconsistente (AP-13)
File: routes/task_routes.py:113, 166-169, 182; routes/report_routes.py:196-197; routes/user_routes.py:102-103, 124-125
Description: priority como string gera TypeError (500); PUT /tasks com title null gera TypeError; PUT /categories sem corpo quebra em 'name' in None; name e active de usuário são gravados sem validação.
Impact: Erros 500 para entradas inválidas e dados inválidos persistidos.
Recommendation: T-06/T-09 — validators no controller lançando 400.

### [MEDIUM] Error handling descentralizado / except nu (AP-14)
File: routes/task_routes.py:62, 137, 204, 236; routes/user_routes.py:130, 149; routes/report_routes.py:186, 207, 221; utils/helpers.py:46, 49, 88
Description: 12 blocos except: sem tipo, engolindo qualquer exceção; não existe errorhandler global.
Impact: Bugs mascarados e respostas inconsistentes.
Recommendation: T-09 — AppError + @app.errorhandler.

### [MEDIUM] API deprecated: datetime.utcnow() (AP-16)
File: models/task.py:15, 16, 52; models/category.py:11; models/user.py:14; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66, 67, 69, 70, 74
Description: datetime.utcnow() está deprecated desde o Python 3.12 (o seed emite DeprecationWarning no Python 3.13).
Impact: Remoção anunciada em versão futura; datetimes ambíguos.
Recommendation: T-12 — helper utcnow() baseado em datetime.now(timezone.utc).

### [MEDIUM] API deprecated: Query.get() do SQLAlchemy (AP-16)
File: routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213
Description: 16 chamadas a Model.query.get(id), API legada no SQLAlchemy 2.x.
Impact: Gera LegacyAPIWarning e será removida; substituto oficial é Session.get.
Recommendation: T-12 — db.session.get(Model, id).

### [MEDIUM] Debug/configuração insegura de runtime (AP-17)
File: app.py:15, 34
Description: app.run(debug=True, host='0.0.0.0') fixo e CORS(app) aberto.
Impact: Debugger do Werkzeug exposto na rede (execução remota de código).
Recommendation: T-01 — FLASK_DEBUG/HOST/PORT/CORS_ORIGINS via ambiente.

### [LOW] print como log (AP-18)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39, 41
Description: print() para log de operações e erros.
Impact: Sem nível nem destino configurável.
Recommendation: T-12 — logging.

### [LOW] Imports, dependências e código sem uso (AP-19)
File: app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8; models/task.py:3; utils/helpers.py:3-7, 57-116; services/notification_service.py:1-48; requirements.txt:4-6
Description: Imports nunca usados (os, sys, json, time, hashlib, math, format_date, calculate_percentage); process_task_data e as constantes de helpers nunca são chamadas; NotificationService não é usado por nenhum módulo; marshmallow, requests e python-dotenv nunca são importados.
Impact: Código morto que engana o leitor e dependências instaladas sem motivo.
Recommendation: T-12 — remover ou passar a usar de fato.

### [LOW] Magic numbers/strings (AP-20)
File: routes/task_routes.py:96-100, 110, 113, 177, 182; routes/user_routes.py:64, 71, 115, 120; routes/report_routes.py:180
Description: Listas de status e roles, limites de título (3/200), prioridade (1–5), senha mínima 4 e cor '#000000' como literais repetidos (enquanto utils/helpers.py:110-116 define constantes que ninguém usa).
Impact: Regras espalhadas e fáceis de divergir.
Recommendation: T-12 — constantes de domínio únicas.

## Deprecated APIs
- datetime.utcnow() → datetime.now(timezone.utc) (22 ocorrências, ver finding acima)
- Model.query.get(id) → db.session.get(Model, id) (16 ocorrências, ver finding acima)

================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

> Confirmação: a execução parou aqui; a Fase 3 só começou depois do "y", dado pela instrução de execução completa do desafio. Nenhum arquivo do projeto foi alterado antes disso.
