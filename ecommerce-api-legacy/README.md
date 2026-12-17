# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, refatorada para MVC pela skill `refactor-arch` (ver `../reports/audit-project-2.md`).

## Estrutura

```
src/app.js                 # composition root: cria dependências, registra rotas e sobe o servidor
src/config/index.js        # configuração via variáveis de ambiente
src/database/              # conexão promisificada + transação, schema e seed
src/models/                # acesso a dados por tabela + relatório (JOIN único)
src/services/              # pagamento (gateway simulado), hash de senha (scrypt), cache
src/controllers/           # fluxo de checkout, relatório e exclusão de usuário
src/routes/index.js        # Router Express (camada de rotas/views)
src/middlewares/           # error handler central, asyncHandler, token admin
scripts/smoke_test.sh      # smoke test dos endpoints originais
```

## Como rodar

```bash
npm install
ADMIN_TOKEN=<token> npm start
```

A aplicação sobe em `http://localhost:3000` (`PORT` configurável). O banco SQLite é em memória (`DATABASE_FILE`) e carrega seeds no boot.
As rotas `/api/admin/*` e `DELETE /api/users/:id` exigem o header `X-Admin-Token`; sem `ADMIN_TOKEN` definido respondem 403.
Exemplos de requisições em `api.http`.

## Validação

```bash
ADMIN_TOKEN=<token> bash scripts/smoke_test.sh   # com a API no ar
```
