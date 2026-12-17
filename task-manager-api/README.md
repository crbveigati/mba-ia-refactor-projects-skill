# task-manager-api

API de Task Manager em Python/Flask, refatorada pela skill `refactor-arch` (ver `../reports/audit-project-3.md`). O projeto já tinha `models/`, `routes/`, `services/` e `utils/`; a refatoração manteve esses nomes e adicionou as camadas que faltavam.

## Estrutura

```
app.py                 # entry point / composition root (create_app)
config/settings.py     # configuração via ambiente (.env com python-dotenv)
models/                # SQLAlchemy models (to_dict sem senha, is_overdue único) + constantes
controllers/           # fluxo e validação de tasks, users, reports e categories
routes/                # Blueprints finos (camada de rotas/views)
services/              # autenticação (token assinado) e notificações (SMTP injetado)
middlewares/           # error handler central
utils/helpers.py       # helpers puros (utcnow, e-mail, datas)
seed.py                # dados de exemplo (usa create_app)
scripts/smoke_test.sh  # smoke test de todos os endpoints originais
```

## Como rodar

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # opcional: defina SECRET_KEY
.venv/bin/python seed.py
.venv/bin/python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (HOST/PORT configuráveis). Rode o `seed.py` antes do primeiro boot.

## Validação

```bash
bash scripts/smoke_test.sh   # com a API no ar, logo depois do seed
```
