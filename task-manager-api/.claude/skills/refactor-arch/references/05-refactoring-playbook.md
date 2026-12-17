# 05 — Playbook de Refatoração (Fase 3)

12 padrões de transformação. Cada um diz **quando usar** (anti-patterns que resolve), **como** e traz
código **antes/depois** (Python e/ou JavaScript). Adapte a sintaxe à stack detectada na Fase 1.

| ID | Transformação | Resolve |
|---|---|---|
| T-01 | Extrair configuração e segredos para módulo de config + env | AP-01, AP-17 |
| T-02 | Extrair Model por entidade (dados + serialização) | AP-03, AP-12 |
| T-03 | Parametrizar queries | AP-02 |
| T-04 | Conexão gerenciada, transações e eliminação de N+1 | AP-08, AP-10, AP-11, AP-15 |
| T-05 | Extrair Controller da rota | AP-03, AP-07 |
| T-06 | Extrair Service de regra de negócio/integração | AP-07, AP-12, AP-13 |
| T-07 | Injeção de dependência e composition root | AP-08, AP-09 |
| T-08 | Rotas finas em Blueprint/Router (Views) | AP-03, AP-07 |
| T-09 | Error handling centralizado | AP-13, AP-14 |
| T-10 | Proteger endpoints admin e serializar sem dados sensíveis | AP-04, AP-05 |
| T-11 | Hash de senha forte com migração transparente | AP-06 |
| T-12 | Substituir APIs deprecated, logger, constantes e limpeza | AP-16, AP-18, AP-19, AP-20 |

---

## T-01 — Extrair configuração e segredos
**Quando:** AP-01, AP-17. **Como:** criar `config/settings.py` (ou `src/config/index.js`) que lê o ambiente;
segredo sem valor → gerar aleatório em dev (com aviso) ou desabilitar o recurso. Criar `.env.example`.

Antes (Python):
```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
app.run(host="0.0.0.0", port=5000, debug=True)
```
Depois:
```python
# config/settings.py
import os, secrets
class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
# app.py
app.config.from_object(Settings)
app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
```
Antes (JS):
```js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_123", port: 3000 };
```
Depois:
```js
// src/config/index.js
module.exports = Object.freeze({
  port: Number(process.env.PORT || 3000),
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '', // nunca versionado
});
```

## T-02 — Extrair Model por entidade
**Quando:** AP-03 (arquivo de models com vários domínios), AP-12 (mapeamento linha→dict repetido).
**Como:** um módulo por entidade com as queries daquela tabela e **uma** função de serialização.

Antes:
```python
# models.py (314 linhas, 4 domínios)
def get_todos_produtos():
    cursor.execute("SELECT * FROM produtos")
    for row in rows:
        result.append({"id": row["id"], "nome": row["nome"], ...})   # repetido em 3 funções
```
Depois:
```python
# models/produto_model.py
COLUNAS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")
def _to_dict(row):
    return {c: row[c] for c in COLUNAS}
def listar(db):
    return [_to_dict(r) for r in db.execute("SELECT * FROM produtos").fetchall()]
def buscar_por_id(db, produto_id):
    row = db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return _to_dict(row) if row else None
```

## T-03 — Parametrizar queries
**Quando:** AP-02. **Como:** substituir toda concatenação por placeholders; filtros dinâmicos montam
apenas a **estrutura** (cláusulas fixas) e acumulam os valores numa lista.

Antes:
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
query += " AND (nome LIKE '%" + termo + "%')"
```
Depois:
```python
row = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
clauses, params = ["1=1"], []
if termo:
    clauses.append("(nome LIKE ? OR descricao LIKE ?)"); params += [f"%{termo}%"] * 2
db.execute(f"SELECT * FROM produtos WHERE {' AND '.join(clauses)}", params)  # só estrutura fixa interpolada
```
JS: `db.get("SELECT * FROM users WHERE email = ?", [email])`.

## T-04 — Conexão gerenciada, transações e fim do N+1
**Quando:** AP-08, AP-10, AP-11, AP-15.

Antes (conexão global + N+1):
```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
...
for row in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in itens:
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```
Depois:
```python
# models/database.py
from flask import g, current_app
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db
def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None: db.close()
# app factory: app.teardown_appcontext(close_db)

# models/pedido_model.py — 2 queries no total, com JOIN
itens = db.execute("""SELECT i.*, p.nome AS produto_nome FROM itens_pedido i
                      LEFT JOIN produtos p ON p.id = i.produto_id
                      WHERE i.pedido_id IN (%s)""" % ",".join("?" * len(ids)), ids).fetchall()
```
Transação (Python): `with db:` (commit/rollback automático do sqlite3).
SQLAlchemy N+1: `Task.query.options(joinedload(Task.user), joinedload(Task.category))` e
contagens com `db.session.query(Task.status, func.count()).group_by(Task.status)`.

Antes (JS, callbacks + contador manual):
```js
db.all("SELECT * FROM courses", [], (err, courses) => {
  courses.forEach(c => { db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrs) => {
    enrs.forEach(e => { db.get("SELECT name FROM users WHERE id = ?", [e.user_id], (err, u) => { /* pending-- */ }); });
  }); });
});
```
Depois (promisificado, 1 query, transação):
```js
const all = (sql, p = []) => new Promise((ok, ko) => db.all(sql, p, (e, r) => (e ? ko(e) : ok(r))));
async function transaction(work) {
  await run('BEGIN'); try { const r = await work(); await run('COMMIT'); return r; }
  catch (e) { await run('ROLLBACK'); throw e; }
}
const rows = await all(`SELECT c.id, c.title, u.name, p.amount, p.status FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id ORDER BY c.id, e.id`);
```

## T-05 — Extrair Controller da rota
**Quando:** AP-07, AP-03. **Como:** o controller recebe dados já extraídos do request, valida, chama
models/services e devolve o payload (ou lança `AppError`). A rota só traduz HTTP.

Antes:
```python
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    ... 60 linhas de validação + ORM ...
```
Depois:
```python
# controllers/task_controller.py
def create_task(data):
    if not data: raise ValidationError('Dados inválidos')
    fields = task_validator.validate_create(data)       # lança ValidationError/NotFoundError
    return task_model.create(**fields).to_dict()
# routes/task_routes.py
@task_bp.post('/tasks')
def create_task():
    return jsonify(task_controller.create_task(request.get_json(silent=True))), 201
```

## T-06 — Extrair Service (regra de negócio / integração)
**Quando:** AP-07 (desconto, pagamento, notificação no handler), AP-12, AP-13.

Antes:
```python
print("ENVIANDO EMAIL: Pedido " + str(pedido_id) + " criado")
desconto = 0
if faturamento > 10000: desconto = faturamento * 0.1
```
Depois:
```python
# services/notification_service.py
class NotificationService:
    def __init__(self, logger): self._log = logger
    def pedido_criado(self, pedido_id, usuario_id):
        self._log.info("Notificação: pedido %s criado para usuário %s", pedido_id, usuario_id)
# services/desconto_service.py
FAIXAS_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
def calcular_desconto(faturamento):
    return next((faturamento * taxa for limite, taxa in FAIXAS_DESCONTO if faturamento > limite), 0)
```
JS: `paymentService.charge(card, amount)` encapsulando a regra "cartão começa com 4 = aprovado"
e sem logar o número do cartão.

## T-07 — Injeção de dependência e composition root
**Quando:** AP-08, AP-09.

Antes:
```js
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  setupRoutes(app) { app.post('/api/checkout', (req, res) => { this.db.get(...) }); }
}
```
Depois:
```js
// src/app.js (composition root)
const db = await createDatabase(config.databaseFile);
const models = createModels(db);
const controllers = createControllers({ models, paymentService: createPaymentService(config), passwordHasher });
app.use('/api', createRoutes(controllers));
```
Python: `create_app(config_object=Settings)` + `NotificationService(smtp_host=cfg.SMTP_HOST, ...)` criado na
factory e guardado em `app.extensions`; nada de `from app import app` dentro de outros módulos.

## T-08 — Rotas finas (Views) em Blueprint/Router
**Quando:** AP-03, AP-07.

Antes:
```python
app.add_url_rule("/produtos", "listar_produtos", controllers.listar_produtos, methods=["GET"])
# 20 linhas iguais no app.py
```
Depois:
```python
# views/produto_routes.py
bp = Blueprint("produtos", __name__)
@bp.get("/produtos")
def listar():
    return jsonify({"dados": produto_controller.listar(), "sucesso": True}), 200
# app.py
for bp in (produto_routes.bp, usuario_routes.bp, pedido_routes.bp): app.register_blueprint(bp)
```
JS: `const router = express.Router(); router.post('/checkout', asyncHandler(checkoutController.checkout));`

## T-09 — Error handling centralizado
**Quando:** AP-13, AP-14. **Como:** exceções de domínio + um handler que mantém o formato de erro da API.

Antes:
```python
def buscar_produto(id):
    try:
        ...
    except Exception as e:
        return jsonify({"erro": str(e)}), 500     # repetido em todo handler
```
Depois:
```python
# middlewares/error_handler.py
class AppError(Exception):
    def __init__(self, message, status=400, extra=None):
        super().__init__(message); self.message, self.status, self.extra = message, status, extra or {}
class NotFoundError(AppError):
    def __init__(self, message): super().__init__(message, 404)
def register_error_handlers(app, error_key="erro"):
    @app.errorhandler(AppError)
    def _app_error(e): return jsonify({error_key: e.message, **e.extra}), e.status
    @app.errorhandler(Exception)
    def _unexpected(e):
        if isinstance(e, HTTPException): return e
        app.logger.exception("Erro inesperado"); return jsonify({error_key: "Erro interno"}), 500
```
JS:
```js
// src/middlewares/errorHandler.js
class AppError extends Error { constructor(status, message) { super(message); this.status = status; } }
function errorHandler(err, req, res, next) {
  if (err instanceof AppError) return res.status(err.status).send(err.message);
  console.error(err); return res.status(500).send('Erro interno');
}
const asyncHandler = fn => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
```

## T-10 — Proteger endpoints admin e serializar sem dados sensíveis
**Quando:** AP-04, AP-05.

Antes:
```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json()["sql"])
...
"secret_key": "minha-chave-super-secreta-123"      # no /health
{"id": ..., "senha": row["senha"]}                 # em /usuarios
```
Depois:
```python
# middlewares/auth.py
def require_admin(view):
    @wraps(view)
    def wrapper(*a, **kw):
        token = current_app.config.get("ADMIN_TOKEN")
        if not token or not hmac.compare_digest(request.headers.get("X-Admin-Token", ""), token):
            raise AppError("Acesso negado", 403)
        return view(*a, **kw)
    return wrapper
# serialização: senha nunca sai; health sem segredos; /admin/query só SELECT
```

## T-11 — Hash de senha forte com migração transparente
**Quando:** AP-06.

Antes:
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
```js
function badCrypto(pwd) { let h = ""; for (let i = 0; i < 10000; i++) h += Buffer.from(pwd).toString('base64').substring(0, 2); return h.substring(0, 10); }
```
Depois:
```python
from werkzeug.security import generate_password_hash, check_password_hash
def set_password(self, pwd): self.password = generate_password_hash(pwd)
def check_password(self, pwd):
    if len(self.password) == 32 and "$" not in self.password:          # hash MD5 legado
        ok = hmac.compare_digest(self.password, hashlib.md5(pwd.encode()).hexdigest())
        if ok: self.set_password(pwd)                                    # rehash no login
        return ok
    return check_password_hash(self.password, pwd)
```
```js
const crypto = require('node:crypto');
function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `scrypt$${salt}$${crypto.scryptSync(pwd, salt, 64).toString('hex')}`;
}
```

## T-12 — APIs deprecated, logger, constantes e limpeza
**Quando:** AP-16, AP-18, AP-19, AP-20.

Antes:
```python
import os, sys, json, datetime        # sem uso
created_at = db.Column(db.DateTime, default=datetime.utcnow)
task = Task.query.get(task_id)
print(f"Task criada: {task.id}")
if status not in ['pending', 'in_progress', 'done', 'cancelled']: ...
```
Depois:
```python
from datetime import datetime, timezone
def utcnow(): return datetime.now(timezone.utc).replace(tzinfo=None)   # mantém o formato naive do banco
created_at = db.Column(db.DateTime, default=utcnow)
task = db.session.get(Task, task_id)
logger.info("Task criada: %s", task.id)
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")       # constants.py, usado em todo lugar
```
Remova do manifesto dependências que nenhum arquivo importa e apague funções/variáveis mortas
(ex.: `globalCache`/`totalRevenue` exportados e nunca usados de fato).
