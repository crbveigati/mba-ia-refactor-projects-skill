# 04 — Guidelines de Arquitetura MVC (Fase 3)

## Camadas e responsabilidades

| Camada | Responsabilidade | Pode | Não pode |
|---|---|---|---|
| **config/** | Ler configuração do ambiente (env vars, `.env`) com defaults seguros | ler `os.environ`/`process.env` | ter segredo literal; importar outras camadas |
| **models/** | Representar dados e encapsular **todo** acesso a dados (SQL/ORM), serialização (`to_dict`) e regras intrínsecas da entidade | executar queries parametrizadas; usar transações | conhecer HTTP (`request`, `req/res`, status codes) |
| **services/** (opcional, recomendado) | Regras de negócio que envolvem várias entidades ou integrações externas (pagamento, e-mail, notificação, hash de senha) | orquestrar models; chamar integrações recebidas por injeção | conhecer HTTP |
| **controllers/** | Fluxo da aplicação para cada caso de uso: valida a entrada, chama models/services, decide o resultado ou lança erro de domínio | lançar `AppError`/`NotFoundError`; montar o payload de resposta | executar SQL; acessar `request` global (recebe os dados já extraídos) |
| **views/** ou **routes/** | Camada HTTP: mapear URL+método → controller, extrair parâmetros/corpo, serializar a resposta (JSON) e status | `Blueprint`/`Router`, `jsonify`/`res.json` | regra de negócio; SQL |
| **middlewares/** | Preocupações transversais: error handler central, autenticação admin, logging de request | registrar handlers globais | regra de negócio |
| **entry point** | Composition root: cria a app (factory), injeta dependências, registra rotas e middlewares, sobe o servidor | `create_app()`, `app.listen` | lógica de negócio |

> Em APIs JSON a "View" é a representação devolvida ao cliente: a camada de rotas + serialização.
> Por isso `views/` e `routes/` são nomes equivalentes — preserve o que o projeto já usa.

## Regra de dependência

```
routes/views  →  controllers  →  services  →  models  →  database/config
middlewares   →  (erros de domínio)            config ← todos
```
Dependências só apontam para baixo. Models nunca importam controllers/routes. Nenhuma camada importa
o objeto `app` global (use `current_app` / injeção).

## Princípios obrigatórios

1. **Config fora do código:** segredos só via ambiente. Sem valor → gerar aleatório em dev com aviso,
   ou desabilitar o recurso (ex.: endpoint admin responde 403 se `ADMIN_TOKEN` não estiver definido).
   Versione `.env.example` sem valores reais.
2. **Queries parametrizadas** em 100% dos acessos.
3. **Conexão gerenciada:** uma conexão por requisição (Flask `g` + `teardown_appcontext`) ou pool/handle
   único injetado (Node) — nunca estado global mutável espalhado.
4. **Erros de domínio + handler central:** controllers lançam `AppError(status, mensagem)`; um único
   handler converte em resposta no **mesmo formato** que a API já usava. Erros inesperados → log + 500
   genérico (sem `str(e)` para o cliente).
5. **Serialização segura:** `to_dict`/serializer nunca inclui senha/hash/segredo.
6. **Contrato preservado:** mesmos caminhos, métodos, chaves JSON e status codes.
7. **Sem código morto** e sem dependências não usadas.

## Layouts alvo por stack

### Python / Flask (monolito → MVC)
```
app.py                    # entry point: from app_factory import create_app (ou create_app aqui)
config/settings.py        # Config a partir do ambiente
models/
  database.py             # conexão por request, schema, seed
  <entidade>_model.py     # SQL parametrizado + to_dict
controllers/<entidade>_controller.py
services/<integração>_service.py
views/<entidade>_routes.py   # Blueprints
middlewares/error_handler.py # AppError + @app.errorhandler
middlewares/auth.py          # require_admin
scripts/smoke_test.sh
.env.example
```

### Python / Flask já em camadas (models/routes/services/utils)
Mantenha `models/`, `routes/`, `services/`; **adicione** `controllers/`, `config/`, `middlewares/`; mova regra
das rotas para controllers/services; `utils/` fica só com helpers puros (sem regra de domínio).

### Node.js / Express
```
src/app.js                # composition root: createApp() + listen
src/config/index.js       # process.env com defaults seguros
src/database/connection.js# abre o banco, schema, seed, helpers promisificados (run/get/all/transaction)
src/models/<entidade>Model.js
src/services/<integração>Service.js
src/controllers/<caso>Controller.js
src/routes/index.js       # express.Router → controllers
src/middlewares/errorHandler.js  # AppError + (err, req, res, next)
src/middlewares/asyncHandler.js
scripts/smoke_test.sh
.env.example
```

### Outras stacks
Aplique os mesmos papéis com a convenção da linguagem (ex.: Go `internal/handler`, `internal/service`,
`internal/repository`; Spring `controller/service/repository`). O que importa é a regra de dependência.

## Checklist de pronto (Fase 3)

- [ ] Estrutura segue o layout acima (ou a adaptação justificada)
- [ ] Nenhum segredo literal; config em módulo próprio; `.env.example` criado
- [ ] Models abstraem os dados (nenhum SQL fora de models/database)
- [ ] Rotas/views só roteiam e serializam
- [ ] Controllers concentram o fluxo; services encapsulam integrações
- [ ] Error handling centralizado
- [ ] Entry point claro e o comando de start original continua funcionando
- [ ] App sobe sem erro e todos os endpoints originais respondem (06-validation.md)
