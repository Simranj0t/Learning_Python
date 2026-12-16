"""Sample web application (Flask + SQLite) used as the system under test."""
import secrets
import sqlite3

from flask import Flask, g, jsonify, request

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL CHECK(price >= 0),
  stock INTEGER NOT NULL CHECK(stock >= 0));
CREATE TABLE IF NOT EXISTS orders(
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
  product_id INTEGER NOT NULL REFERENCES products(id),
  quantity INTEGER NOT NULL CHECK(quantity > 0), total REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'CREATED');
"""

LOGIN_PAGE = """<!doctype html><title>Login</title><h1>Sign in</h1>
<input id="username" placeholder="Username"><br>
<input id="password" type="password" placeholder="Password"><br>
<button id="login-btn">Login</button><p id="error" style="color:red"></p>
<script>
document.getElementById('login-btn').onclick = async () => {
  const r = await fetch('/api/login', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({username: username.value, password: password.value})});
  const d = await r.json();
  if (r.ok) { localStorage.token = d.token; location.href = '/shop'; }
  else document.getElementById('error').textContent = d.error;
};
</script>"""

SHOP_PAGE = """<!doctype html><title>Shop</title><h1>Products</h1>
<button id="logout-btn">Logout</button>
<table id="products"><thead><tr><th>Name</th><th>Price</th><th>Stock</th><th></th></tr></thead><tbody></tbody></table>
<p id="order-status"></p>
<script>
if (!localStorage.token) location.href = '/';
document.getElementById('logout-btn').onclick = () => { localStorage.removeItem('token'); location.href = '/'; };
async function load() {
  const items = await (await fetch('/api/products')).json();
  document.querySelector('#products tbody').innerHTML = items.map(p =>
    `<tr data-id="${p.id}"><td class="name">${p.name}</td><td class="price">${p.price.toFixed(2)}</td>
     <td class="stock">${p.stock}</td><td><button class="order-btn">Order</button></td></tr>`).join('');
  document.querySelectorAll('.order-btn').forEach(b => b.onclick = async () => {
    const id = +b.closest('tr').dataset.id;
    const r = await fetch('/api/orders', {method:'POST',
      headers:{'Content-Type':'application/json', Authorization:'Bearer ' + localStorage.token},
      body: JSON.stringify({product_id: id, quantity: 1})});
    const d = await r.json();
    document.getElementById('order-status').textContent = r.ok ? 'Order #' + d.id + ' placed' : d.error;
    load();
  });
}
load();
</script>"""


def init_db(path):
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    if not con.execute("SELECT 1 FROM users").fetchone():
        con.execute("INSERT INTO users(username,password) VALUES('alice','wonderland1')")
        con.executemany(
            "INSERT INTO products(name,price,stock) VALUES(?,?,?)",
            [("Laptop", 999.99, 10), ("Mouse", 19.5, 100), ("Keyboard", 49.0, 50)],
        )
    con.commit()
    con.close()


def create_app(db_path):
    init_db(db_path)
    app = Flask(__name__)
    tokens = {}  # token -> user_id

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(db_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        con = g.pop("db", None)
        if con:
            con.close()

    def current_user():
        auth = request.headers.get("Authorization", "")
        return tokens.get(auth.removeprefix("Bearer ").strip())

    @app.get("/")
    def login_page():
        return LOGIN_PAGE

    @app.get("/shop")
    def shop_page():
        return SHOP_PAGE

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    @app.post("/api/login")
    def login():
        body = request.get_json(silent=True) or {}
        row = db().execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (body.get("username"), body.get("password")),
        ).fetchone()
        if not row:
            return jsonify(error="Invalid credentials"), 401
        token = secrets.token_hex(16)
        tokens[token] = row["id"]
        return {"token": token}

    @app.get("/api/products")
    def products():
        return jsonify([dict(r) for r in db().execute("SELECT * FROM products ORDER BY id")])

    @app.get("/api/products/<int:pid>")
    def product(pid):
        row = db().execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        return (jsonify(dict(row)), 200) if row else (jsonify(error="Product not found"), 404)

    @app.post("/api/orders")
    def create_order():
        uid = current_user()
        if not uid:
            return jsonify(error="Unauthorized"), 401
        body = request.get_json(silent=True) or {}
        qty = body.get("quantity")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            return jsonify(error="quantity must be a positive integer"), 400
        prod = db().execute("SELECT * FROM products WHERE id=?", (body.get("product_id"),)).fetchone()
        if not prod:
            return jsonify(error="Product not found"), 404
        if prod["stock"] < qty:
            return jsonify(error="Insufficient stock"), 409
        total = round(prod["price"] * qty, 2)
        con = db()
        cur = con.execute(
            "INSERT INTO orders(user_id,product_id,quantity,total) VALUES(?,?,?,?)",
            (uid, prod["id"], qty, total),
        )
        con.execute("UPDATE products SET stock = stock - ? WHERE id=?", (qty, prod["id"]))
        con.commit()
        return jsonify(id=cur.lastrowid, total=total, status="CREATED"), 201

    @app.get("/api/orders/<int:oid>")
    def get_order(oid):
        uid = current_user()
        if not uid:
            return jsonify(error="Unauthorized"), 401
        row = db().execute("SELECT * FROM orders WHERE id=? AND user_id=?", (oid, uid)).fetchone()
        return (jsonify(dict(row)), 200) if row else (jsonify(error="Order not found"), 404)

    return app


if __name__ == "__main__":
    create_app("shop.db").run(port=5000)
