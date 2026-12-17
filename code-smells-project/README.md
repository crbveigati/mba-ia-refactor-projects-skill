# code-smells-project

API de E-commerce em Python/Flask, refatorada para MVC pela skill `refactor-arch` (ver `../reports/audit-project-1.md`).

## Estrutura

```
app.py                 # entry point / composition root (create_app)
config/settings.py     # configuração via variáveis de ambiente
models/                # acesso a dados (SQL parametrizado), schema/seed, constantes de domínio
controllers/           # fluxo dos casos de uso + validações
services/              # regra de desconto e notificações
views/                 # Blueprints (rotas HTTP + serialização JSON)
middlewares/           # error handler central e proteção admin
scripts/smoke_test.sh  # smoke test de todos os endpoints originais
```

## Como rodar

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # opcional: exporte SECRET_KEY e ADMIN_TOKEN
.venv/bin/python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (HOST/PORT configuráveis). O banco SQLite (`loja.db`) é criado no primeiro boot com produtos e usuários de exemplo (senhas gravadas como hash).
Os endpoints `/admin/*` exigem o header `X-Admin-Token` igual a `ADMIN_TOKEN`; sem `ADMIN_TOKEN` definido eles respondem 403.

## Validação

```bash
ADMIN_TOKEN=<token> bash scripts/smoke_test.sh   # com a API no ar
```
