import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-in-production")
database_url = os.getenv("DATABASE_URL", "sqlite:///inventory.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    sku = db.Column(db.String(60), unique=True, nullable=False)
    category = db.Column(db.String(80), nullable=False, default="General")
    quantity = db.Column(db.Integer, nullable=False, default=0)
    min_stock = db.Column(db.Integer, nullable=False, default=5)
    price = db.Column(db.Float, nullable=False, default=0)

    @property
    def low_stock(self):
        return self.quantity <= self.min_stock

with app.app_context():
    db.create_all()
    if Product.query.count() == 0:
        db.session.add_all([
            Product(name="Wireless Mouse", sku="ACC-001", category="Accessories", quantity=24, min_stock=8, price=14.99),
            Product(name="Mechanical Keyboard", sku="ACC-002", category="Accessories", quantity=6, min_stock=10, price=59.00),
            Product(name="USB-C Hub", sku="ACC-003", category="Electronics", quantity=3, min_stock=5, price=27.50),
            Product(name="Laptop Stand", sku="OFF-001", category="Office", quantity=18, min_stock=5, price=32.00),
        ])
        db.session.commit()

@app.route("/")
def dashboard():
    products = Product.query.order_by(Product.name.asc()).all()
    total_products = Product.query.count()
    total_units = db.session.query(func.coalesce(func.sum(Product.quantity), 0)).scalar()
    low_stock_count = Product.query.filter(Product.quantity <= Product.min_stock).count()
    inventory_value = db.session.query(func.coalesce(func.sum(Product.quantity * Product.price), 0)).scalar()
    return render_template("index.html", products=products,
        total_products=total_products, total_units=total_units,
        low_stock_count=low_stock_count, inventory_value=inventory_value)

@app.route("/products/add", methods=["POST"])
def add_product():
    try:
        product = Product(
            name=request.form["name"].strip(),
            sku=request.form["sku"].strip().upper(),
            category=request.form.get("category", "General").strip() or "General",
            quantity=max(0, int(request.form.get("quantity", 0))),
            min_stock=max(0, int(request.form.get("min_stock", 5))),
            price=max(0, float(request.form.get("price", 0)))
        )
        db.session.add(product)
        db.session.commit()
        flash("Product added successfully.", "success")
    except Exception as exc:
        db.session.rollback()
        flash("Could not add product. Check that the SKU is unique and all values are valid.", "error")
    return redirect(url_for("dashboard"))

@app.route("/products/<int:product_id>/update", methods=["POST"])
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        product.name = request.form["name"].strip()
        product.category = request.form.get("category", "General").strip() or "General"
        product.quantity = max(0, int(request.form["quantity"]))
        product.min_stock = max(0, int(request.form["min_stock"]))
        product.price = max(0, float(request.form["price"]))
        db.session.commit()
        flash("Product updated.", "success")
    except Exception:
        db.session.rollback()
        flash("Invalid product details.", "error")
    return redirect(url_for("dashboard"))

@app.route("/products/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/api/products")
def api_products():
    products = Product.query.order_by(Product.id).all()
    return jsonify([{
        "id": p.id, "name": p.name, "sku": p.sku, "category": p.category,
        "quantity": p.quantity, "min_stock": p.min_stock, "low_stock": p.low_stock,
        "price": p.price
    } for p in products])

@app.route("/health")
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify(status="healthy", database="connected"), 200
    except Exception:
        return jsonify(status="unhealthy", database="disconnected"), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
