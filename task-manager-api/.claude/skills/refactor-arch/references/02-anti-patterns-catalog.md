# 02 — Catálogo de Anti-patterns (Fase 2)

20 anti-patterns, cada um com **sinais de detecção** concretos (o que procurar e como) e
**severidade padrão**. Os sinais trazem exemplos para Python e JavaScript, mas a ideia vale para
qualquer stack: traduza o sinal para a sintaxe encontrada na Fase 1.

## Escala de severidade

- **CRITICAL** — falha grave de arquitetura ou segurança: expõe dados sensíveis, permite ataque
  (SQL injection, credencial no código, endpoint destrutivo aberto) ou viola completamente a
  separação de responsabilidades (God class com banco + regra + roteamento).
- **HIGH** — forte violação de MVC/SOLID que dificulta muito manutenção e testes: regra de negócio
  pesada no controller/rota, acoplamento sem injeção de dependência, estado global mutável,
  escrita multi-etapa sem transação, senha com hash fraco.
- **MEDIUM** — padronização, duplicação, performance moderada: N+1, validação ausente ou
  duplicada, error handling espalhado, callback hell, API deprecated, debug ligado.
- **LOW** — legibilidade: nomes ruins, magic numbers, imports/dependências sem uso, print como log.

Ajuste de severidade: suba um nível quando o problema está num fluxo de dinheiro/autenticação ou
expõe dados pessoais; desça um nível quando o código é só de seed/script local. Justifique no Impact.

## Tabela-resumo

| ID | Anti-pattern | Severidade |
|---|---|---|
| AP-01 | Credenciais / segredos hardcoded | CRITICAL |
| AP-02 | SQL Injection (SQL montado por concatenação) | CRITICAL |
| AP-03 | God Class / God File | CRITICAL |
| AP-04 | Endpoint administrativo/destrutivo sem autenticação | CRITICAL |
| AP-05 | Exposição de dados sensíveis (resposta ou log) | CRITICAL |
| AP-06 | Armazenamento de senha inseguro (texto puro, MD5, base64) | HIGH |
| AP-07 | Regra de negócio na rota/controller ("fat controller") | HIGH |
| AP-08 | Estado global mutável / conexão global compartilhada | HIGH |
| AP-09 | Acoplamento forte sem injeção de dependência | HIGH |
| AP-10 | Escrita multi-etapa sem transação / integridade referencial | HIGH |
| AP-11 | Queries N+1 | MEDIUM |
| AP-12 | Lógica duplicada (violação de DRY) | MEDIUM |
| AP-13 | Validação de entrada ausente ou inconsistente | MEDIUM |
| AP-14 | Error handling descentralizado / except genérico | MEDIUM |
| AP-15 | Callback hell / fluxo assíncrono aninhado | MEDIUM |
| AP-16 | Uso de API deprecated | MEDIUM |
| AP-17 | Debug/configuração insegura de runtime | MEDIUM |
| AP-18 | print/console.log como mecanismo de log | LOW |
| AP-19 | Imports, dependências ou código sem uso | LOW |
| AP-20 | Magic numbers/strings e nomes pouco descritivos | LOW |

---

## AP-01 — Credenciais / segredos hardcoded — CRITICAL
**Sinais:**
- Literais atribuídos a chaves sensíveis: `grep -rniE "(secret|password|passwd|pwd|pass|api_?key|token|private_?key|gateway.?key|smtp)\s*[:=]\s*['\"]" .`
- `app.config["SECRET_KEY"] = "..."`, objetos `config = { dbPass: "...", paymentGatewayKey: "pk_live_..." }`.
- Prefixos de chave real: `pk_live_`, `sk_live_`, `AKIA`, `ghp_`.
**Não é finding:** leitura de ambiente (`os.environ`, `process.env`) sem default sensível.
**Correção:** T-01.

## AP-02 — SQL Injection — CRITICAL
**Sinais:**
- SQL montado com concatenação/interpolação: `"SELECT ... " + var`, `f"... {var}"`, `"%s" % var`,
  template literal com `${}` dentro de SQL. Regex: `grep -rnE "(SELECT|INSERT|UPDATE|DELETE)[^\n]*(\"\s*\+|\+\s*\"|\{[a-z_]+\}|%s'\s*%)" .`
- Execução de SQL vindo do request (`cursor.execute(dados["sql"])`).
**Não é finding:** placeholders (`?`, `%s` passados como parâmetro, `:nome`) ou ORM.
**Correção:** T-03.

## AP-03 — God Class / God File — CRITICAL
**Sinais:**
- Um arquivo/classe com 3+ responsabilidades: criação de schema/conexão **e** SQL **e** regra de
  negócio **e** registro de rotas (ex.: classe `AppManager` com `initDb()` + `setupRoutes()`).
- Arquivo de "models" com funções de vários domínios (produtos, usuários, pedidos, relatórios).
- Arquivo > ~300 linhas misturando camadas; nomes genéricos (`Manager`, `utils`, `helpers` com regra de negócio).
**Correção:** T-02, T-05, T-08.

## AP-04 — Endpoint administrativo/destrutivo sem autenticação — CRITICAL
**Sinais:**
- Rotas `/admin/*`, `reset`, `query`, `delete` sem decorator/middleware de auth.
- Endpoint que executa SQL arbitrário ou apaga tabelas.
- Relatórios financeiros/administrativos abertos.
**Correção:** T-10.

## AP-05 — Exposição de dados sensíveis — CRITICAL
**Sinais:**
- Resposta JSON com `senha`, `password`, `secret_key`, `db_path`, hash de senha (`to_dict` que inclui password).
- Log de dados de cartão, senha ou chave: `console.log(``...${cc}... ${config.paymentGatewayKey}``)`, `print("Login ... " + senha)`.
- `str(e)` / stack trace devolvido ao cliente em produção (avaliar com AP-14).
**Correção:** T-10 (serialização segura) e T-01.

## AP-06 — Armazenamento de senha inseguro — HIGH
**Sinais:**
- Senha gravada/comparada em texto puro (`WHERE senha = '...'`, `INSERT ... senha` sem hash).
- `hashlib.md5`, `sha1` sem salt, base64 como "criptografia", loops caseiros (`badCrypto`).
**Correção:** T-11 (werkzeug `generate_password_hash`, bcrypt/argon2, Node `crypto.scrypt`).

## AP-07 — Regra de negócio na rota/controller — HIGH
**Sinais:**
- Handler HTTP com cálculos, regras de desconto, regras de estoque, verificação de status,
  montagem manual de dicionários linha a linha, várias queries.
- Handler com > ~40 linhas ou com `if/elif` de regra de domínio.
- Notificação/efeitos colaterais (e-mail, SMS) disparados dentro do handler.
**Correção:** T-05, T-06.

## AP-08 — Estado global mutável / conexão global — HIGH
**Sinais:**
- `global db_connection`, `let globalCache = {}`, `let totalRevenue = 0`, listas em atributos de
  módulo/classe usadas como "banco".
- Uma conexão SQLite global com `check_same_thread=False` compartilhada entre requisições.
**Correção:** T-04 (conexão por requisição / factory) e T-07.

## AP-09 — Acoplamento forte sem injeção de dependência — HIGH
**Sinais:**
- Controller/rota instancia infraestrutura diretamente (`new sqlite3.Database` dentro da classe de rotas,
  `smtplib.SMTP(...)` dentro do service com host fixo).
- Módulos importando o `app` global para funcionar (import circular `seed -> app`).
- Impossível trocar banco/gateway em teste sem editar o código.
**Correção:** T-07.

## AP-10 — Escrita multi-etapa sem transação / integridade — HIGH
**Sinais:**
- Vários `INSERT/UPDATE` do mesmo fluxo sem `BEGIN/COMMIT/ROLLBACK` (checkout: matrícula + pagamento + log).
- Retorno no meio do loop depois de escrever parte dos dados.
- `DELETE` de entidade pai deixando filhos órfãos (sem cascade nem limpeza).
**Correção:** T-04 (unidade de trabalho) e T-06.

## AP-11 — Queries N+1 — MEDIUM
**Sinais:**
- Query dentro de `for`/`forEach` sobre resultado de outra query (`cursor.execute` ou `Model.query.get` no loop).
- Acesso a relacionamento lazy em loop (`len(u.tasks)` para cada usuário).
- Várias `count()` separadas que caberiam num `GROUP BY`.
**Correção:** T-04 (JOIN / GROUP BY / eager loading).

## AP-12 — Lógica duplicada — MEDIUM
**Sinais:**
- O mesmo bloco (mapeamento de linha→dict, cálculo de "overdue", validação de payload) repetido em
  2+ lugares. Procure blocos de 5+ linhas idênticos ou quase idênticos.
- Método de model existente (`is_overdue`, `to_dict`) ignorado e reimplementado na rota.
**Correção:** T-02 (serialização no model) e T-06.

## AP-13 — Validação de entrada ausente ou inconsistente — MEDIUM
**Sinais:**
- `request.get_json()` usado sem checar `None` (ex.: `dados.get(...)` direto → 500).
- Campos numéricos sem checagem de tipo (`preco < 0` com string → TypeError → 500).
- Regras diferentes para o mesmo campo em create vs update.
- Listas de valores válidos repetidas como literais em vários pontos.
**Correção:** T-06 (validators no controller/service) e T-09.

## AP-14 — Error handling descentralizado — MEDIUM
**Sinais:**
- `try/except Exception` em cada handler devolvendo `str(e)`; `except:` nu.
- Callback com `err` ignorado (`(err, rows) => { rows.length ... }`).
- Ausência de `@app.errorhandler` / middleware `(err, req, res, next)`.
**Correção:** T-09.

## AP-15 — Callback hell — MEDIUM
**Sinais:**
- 3+ níveis de callbacks aninhados (`db.get(..., () => { db.run(..., () => { db.run(...`).
- Contadores manuais para saber quando callbacks paralelos terminaram (`pending--; if (pending === 0)`).
**Correção:** T-04/T-06 (promisificar + async/await).

## AP-16 — Uso de API deprecated — MEDIUM
Compare com a versão **instalada** da linguagem/biblioteca. Sempre informe o substituto moderno.

| Stack | API deprecated (sinal) | Substituto |
|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | `datetime.now(timezone.utc)` |
| SQLAlchemy ≥ 2.0 | `Model.query.get(id)`, `Query.get()` (legacy) | `db.session.get(Model, id)` |
| SQLAlchemy ≥ 2.0 | `engine.execute()`, `session.query(...)` em código novo | `session.execute(select(...))` |
| Flask ≥ 2.3 | `@app.before_first_request`, `flask.json.JSONEncoder`, `app.json_encoder` | inicialização na factory, `app.json` provider |
| Flask ≥ 2.2 | `flask._app_ctx_stack` / `_request_ctx_stack` | `flask.g` / `current_app` |
| Python | `imp`, `distutils`, `asyncio.get_event_loop()` sem loop | `importlib`, `setuptools`, `asyncio.run` |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` |
| Node.js | `url.parse()`, `querystring` | `new URL()`, `URLSearchParams` |
| Node.js | `crypto.createCipher()` | `crypto.createCipheriv()` |
| Express 4 | `req.param()`, `res.send(status)`, `res.json(status, obj)`, `body-parser` separado | `req.params/query/body`, `res.status().send()`, `express.json()` |
| Express | `app.del()` | `app.delete()` |

**Sinais:** `grep -rnE "utcnow\(|\.query\.get\(|before_first_request|new Buffer\(|url\.parse\(|req\.param\(|createCipher\(" .`
Se nada aparecer, registre no relatório "nenhuma API deprecated encontrada" (não invente).
**Correção:** T-12.

## AP-17 — Debug/configuração insegura de runtime — MEDIUM
**Sinais:** `debug=True` fixo, `app.config["DEBUG"] = True`, `host="0.0.0.0"` fixo, CORS liberado para
qualquer origem sem configuração, porta fixa sem variável de ambiente.
**Correção:** T-01.

## AP-18 — print/console.log como log — LOW
**Sinais:** `print(` / `console.log(` em código de aplicação (não em scripts CLI), mensagens tipo
`"ENVIANDO EMAIL"` simulando integração.
**Correção:** T-12 (logger da linguagem: `logging`, `console` encapsulado/pino).

## AP-19 — Imports, dependências ou código sem uso — LOW
**Sinais:** imports não referenciados (`import os, sys, json` sem uso), dependência no manifesto não
importada em lugar nenhum, funções/constantes nunca chamadas, variáveis exportadas mortas.
Ferramentas: `python -m pyflakes`, `ruff check --select F401`, `npx depcheck` — ou grep do nome.
**Correção:** T-12.

## AP-20 — Magic numbers/strings e nomes ruins — LOW
**Sinais:** limiares de regra de negócio soltos (`if faturamento > 10000: desconto = faturamento * 0.1`),
listas de status/categorias repetidas como literais, variáveis de uma letra (`u, e, p, cid, cc`),
chaves de payload abreviadas sem documentação.
**Correção:** T-12 (constantes nomeadas / enums) e renomeação.
