# 01 — Análise de Projeto (Fase 1)

Heurísticas para detectar stack, banco, domínio e arquitetura de **qualquer** projeto backend.
Sempre confirme a heurística lendo o arquivo — nome de arquivo sozinho não é prova.

## 1. Arquivos a ignorar na contagem

`node_modules/`, `venv/`, `.venv/`, `env/`, `__pycache__/`, `.git/`, `.claude/`, `dist/`, `build/`,
`coverage/`, lockfiles (`package-lock.json`, `yarn.lock`, `poetry.lock`, `uv.lock`), bancos (`*.db`, `*.sqlite`),
binários e mídia. Conte **arquivos-fonte** (código + manifesto + scripts de seed) e linhas com `wc -l`.

## 2. Linguagem

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `setup.py`, `Pipfile`, arquivos `*.py` | Python |
| `package.json` + `*.js`/`*.mjs`/`*.cjs` | JavaScript (Node.js) |
| `package.json` + `tsconfig.json` / `*.ts` | TypeScript (Node.js) |
| `go.mod` | Go |
| `pom.xml` / `build.gradle` | Java/Kotlin |
| `Gemfile` | Ruby |
| `composer.json` | PHP |
| `*.csproj` | C# |

Versão da linguagem: `python_requires`/`requires-python`, `.python-version`, `engines.node` no package.json,
`.nvmrc`. Se não houver, escreva "não declarada" e a versão do runtime usado na validação.

## 3. Framework (leia o manifesto + imports)

| Sinal no código | Framework |
|---|---|
| `from flask import Flask`, `Flask(__name__)`, `Blueprint(` | Flask |
| `from fastapi import FastAPI` | FastAPI |
| `django` em INSTALLED_APPS, `manage.py` | Django |
| `require('express')` / `import express`, `app.get(`, `express.Router()` | Express |
| `@nestjs/core` | NestJS |
| `fastify(` | Fastify |
| `koa` | Koa |
| `gin.Default()` | Gin (Go) |
| `@SpringBootApplication` | Spring Boot |

Versão: valor fixado no manifesto (`flask==3.1.1`, `"express": "^4.18.2"`). Com `^`/`~`, informe a faixa
e, se houver lockfile/ambiente instalado, a versão resolvida.

Dependências relevantes: ORM/driver (`sqlite3`, `flask-sqlalchemy`, `sqlalchemy`, `prisma`, `sequelize`, `mongoose`,
`pg`), CORS, validação (`marshmallow`, `pydantic`, `joi`, `zod`), auth, HTTP clients. Marque também as
**declaradas e não importadas** (candidatas a AP-17).

## 4. Banco de dados

| Sinal | Banco / acesso |
|---|---|
| `sqlite3.connect(`, `new sqlite3.Database(`, `sqlite:///` | SQLite (arquivo ou `:memory:`) |
| `postgresql://`, `pg`, `psycopg` | PostgreSQL |
| `mysql://`, `mysql2`, `pymysql` | MySQL |
| `mongodb://`, `mongoose` | MongoDB |
| `db.Model`, `declarative_base` | SQLAlchemy ORM |
| SQL em strings (`"SELECT ...`) | SQL cru (verificar AP-02 e AP-09) |

Tabelas: procure `CREATE TABLE`, `__tablename__`, `class X(db.Model)`, schemas/migrations. Registre se o
schema é criado no boot e se há seed automático (e onde).

## 5. Domínio

Deduza das entidades e rotas: `produtos/pedidos/usuarios` → e-commerce; `courses/enrollments/payments` →
LMS com checkout; `tasks/categories/users/reports` → task manager. Descreva em uma linha com as entidades.

## 6. Mapa de arquitetura

Responda, com arquivo e linha:
- **Entry point:** onde a app é criada e sobe (`app.run`, `app.listen`, `if __name__ == "__main__"`).
- **Roteamento:** `@app.route`, `add_url_rule`, `Blueprint`, `app.get/post`, `router.`.
- **Regra de negócio:** onde ficam cálculos, validações, fluxos (rotas? models? services?).
- **Acesso a dados:** quem executa SQL/ORM.
- **Configuração:** literais de config/segredos vs. variáveis de ambiente.
- **Error handling:** try/except por rota vs. handler central.

Classificação:

| Classificação | Critério |
|---|---|
| Monolítica | rotas, SQL e regra de negócio misturados em 1–4 arquivos; "God class/file" |
| Camadas parciais | existem pastas (`models/`, `routes/`, `services/`), mas rotas fazem query, validação e formatação; sem controllers |
| MVC | models, controllers e views/routes separados, config isolada, erros centralizados |

## 7. Inventário de endpoints

Liste `MÉTODO caminho → handler (arquivo:linha)` para cada rota. Em Flask, também rotas de `@app.route`
fora dos blueprints. Em Express, todas as chamadas `app.<verbo>`/`router.<verbo>`. Esse inventário é o
contrato que a Fase 3 precisa manter respondendo.

## 8. Comandos úteis (agnósticos)

```bash
find . -type f \( -name "*.py" -o -name "*.js" -o -name "*.ts" \) -not -path "*/node_modules/*" -not -path "*/.claude/*" -not -path "*/venv/*" | xargs wc -l
grep -rnE "@(app|[a-z_]+_bp)\.route|add_url_rule|app\.(get|post|put|patch|delete)\(|router\.(get|post|put|patch|delete)\(" --include=*.py --include=*.js .
grep -rnE "CREATE TABLE|__tablename__" .
```
