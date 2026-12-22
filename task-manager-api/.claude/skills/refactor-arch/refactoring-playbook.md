# Playbook de refatoração

Transformações concretas para a Fase 3. Cada item tem exemplo antes/depois. Adapte a sintaxe à stack.

---

## T-01 — Extrair configuração

**Antes (Python):**
```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
```

**Depois:**
```python
# src/config/settings.py
import os
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
```

**Antes (Node):**
```javascript
const config = { paymentGatewayKey: "pk_live_...", port: 3000 };
```

**Depois:**
```javascript
const config = {
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
  port: Number(process.env.PORT) || 3000,
};
```

---

## T-02 — Parametrizar SQL

**Antes:**
```python
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
```

**Depois:**
```python
cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
```

Login compara hash em memória, nunca concatena senha no SQL.

---

## T-03 — Quebrar God Class / God Module

**Antes:** `AppManager` abre SQLite, cria schema, registra rotas e implementa checkout.

**Depois:**
- `models/database.js` — conexão e schema
- `models/courseModel.js` — queries de curso
- `controllers/checkoutController.js` — fluxo de checkout
- `views/routes.js` — `app.post('/api/checkout', ...)`
- `app.js` — composição

---

## T-04 — Separar rotas, controllers e models

**Antes:**
```python
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    # validação + persistência + commit
```

**Depois:**
```python
# views/task_routes.py
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    return TaskController.create()

# controllers/task_controller.py
class TaskController:
    @staticmethod
    def create():
        payload = request.get_json()
        ...
        task = TaskModel.create(...)
        return jsonify(task), 201
```

---

## T-05 — Remover endpoints administrativos inseguros

**Antes:**
```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json().get("sql", ""))
```

**Depois:** rotas removidas. Relatório/README registram: endpoints fora do contrato de produto, removidos por permitirem SQL arbitrário e reset sem autenticação.

---

## T-06 — Hash de senha e serializer seguro

**Antes:**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
return {..., 'password': self.password}
```

**Depois:**
```python
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
return {'id': self.id, 'name': self.name, 'email': self.email, ...}  # sem password
```

Node: `crypto.scryptSync` + salt; nunca `badCrypto`.

---

## T-07 — Eliminar N+1

**Antes:**
```python
for t in tasks:
    user = User.query.get(t.user_id)
    cat = Category.query.get(t.category_id)
```

**Depois:**
```python
tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
```

**Antes (SQL):** loop de pedidos + itens + nome do produto.

**Depois:**
```sql
SELECT p.*, i.produto_id, i.quantidade, i.preco_unitario, pr.nome
FROM pedidos p
LEFT JOIN itens_pedido i ON i.pedido_id = p.id
LEFT JOIN produtos pr ON pr.id = i.produto_id
```

---

## T-08 — Error handler centralizado

**Antes:** cada handler `except Exception as e: return jsonify({"erro": str(e)}), 500`

**Depois (Flask):**
```python
def register_error_handlers(app):
    @app.errorhandler(Exception)
    def handle(err):
        app.logger.exception(err)
        return jsonify({"erro": "Erro interno", "sucesso": False}), 500
```

**Depois (Express):**
```javascript
function errorHandler(err, req, res, next) {
  console.error(err);
  res.status(err.status || 500).json({ error: "Erro interno" });
}
```

---

## T-09 — Conexão por requisição (fim do global mutável)

**Antes:**
```python
db_connection = None

def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect(path, check_same_thread=False)
    return db_connection
```

**Depois:** uma conexão por request, guardada em `flask.g` e fechada no teardown. `check_same_thread=False` sai porque a conexão não é compartilhada entre threads. O schema continua sendo criado uma vez no composition root, com conexão própria que é fechada em seguida.

```python
from flask import g, has_app_context

def connect():
    conn = sqlite3.connect(Settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_db():
    if has_app_context():
        if "db" not in g:
            g.db = connect()
        return g.db
    return connect()

def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# composition root
init_db()  # abre, cria schema, fecha
app.teardown_appcontext(close_db)
```

Node: não deixe um único `sqlite3.Database` global se o finding apontar estado compartilhado; encapsule a conexão no model e feche o que abrir fora do ciclo da request.

---

## T-10 — Substituir APIs deprecated

**Antes:**
```python
created_at = db.Column(db.DateTime, default=datetime.utcnow)
user = User.query.get(user_id)
```

**Depois:**
```python
from datetime import datetime, UTC
created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))
user = db.session.get(User, user_id)
```

---

## T-11 — Transação e integridade

**Antes:** `DELETE FROM users WHERE id = ?` deixa enrollments e payments órfãos.

**Depois:**
```javascript
await run("BEGIN");
await run("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", [id]);
await run("DELETE FROM enrollments WHERE user_id = ?", [id]);
await run("DELETE FROM users WHERE id = ?", [id]);
await run("COMMIT");
```

Checkout/pedido: validar estoque, inserir cabeçalho, itens e baixa de estoque na mesma transação.

---

## T-12 — Validação de input no controller

**Antes:** `if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");`

**Depois:** validar tipos, e-mail, curso existente e cartão não vazio; responder 400 com mensagem clara; 404 se o curso não existir.

---

## T-13 — Constantes no lugar de magic numbers

**Antes:** `if faturamento > 10000: desconto = faturamento * 0.1`

**Depois:**
```python
DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
```

---

## T-15 — Exigir senha no cadastro

**Antes:**
```javascript
if (!user) {
  userId = await userModel.create(name, email, password || "123456");
}
```

**Depois:** se o e-mail ainda não existe, `pwd` é obrigatório. Sem senha, responda 400 e não crie a conta. Não use senha padrão.

```javascript
const existing = await userModel.findByEmail(email);
if (!existing && !password) {
  return res.status(400).send("Bad Request");
}
const userId = existing
  ? existing.id
  : await userModel.create(name, email, password);
```

O mesmo vale para cadastro Python: `senha` vazia responde 400 e não grava usuário.

---

## T-14 — Health check sem vazamento

**Antes:** health devolve `secret_key`, `debug`, path interno.

**Depois:** `{ "status": "ok", "database": "connected", "counts": {...} }` — sem segredos.
