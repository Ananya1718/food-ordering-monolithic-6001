import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
from flask import Flask, render_template, session, redirect, url_for, request

app = Flask(__name__)
app.secret_key = "foodie_secret_key"

def init_db():
    conn = sqlite3.connect("database/foodie.db")

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            rating REAL
        );

        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY,
            restaurant_id INTEGER,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            user_id INTEGER,
            total REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            item_id INTEGER,
            item_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            payment_id TEXT,
            payment_status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            delivery_person TEXT,
            delivery_status TEXT,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
    """)

    conn.commit()
    conn.close()

init_db()

restaurants = [
    {"id": 1, "name": "Pizza Paradise", "category": "Italian", "rating": 4.5},
    {"id": 2, "name": "Burger House", "category": "Fast Food", "rating": 4.3},
    {"id": 3, "name": "Spice Garden", "category": "Indian", "rating": 4.7},
    {"id": 4, "name": "Sweet Treats", "category": "Desserts", "rating": 4.4}
]

menus = {
    1: [
        {"id": 1, "name": "Margherita Pizza", "description": "Classic cheese pizza", "price": 199},
        {"id": 2, "name": "Farmhouse Pizza", "description": "Loaded vegetable pizza", "price": 299}
    ],
    2: [
        {"id": 3, "name": "Classic Burger", "description": "Cheese and vegetable burger", "price": 149},
        {"id": 4, "name": "Double Burger", "description": "Double patty burger", "price": 249}
    ],
    3: [
        {"id": 5, "name": "Paneer Biryani", "description": "Spicy paneer biryani", "price": 199},
        {"id": 6, "name": "Masala Dosa", "description": "Crispy dosa with masala", "price": 99}
    ],
    4: [
        {"id": 7, "name": "Chocolate Cake", "description": "Rich chocolate cake", "price": 129},
        {"id": 8, "name": "Brownie", "description": "Chocolate brownie", "price": 89}
    ]
}

def save_restaurants_and_menus():
    conn = sqlite3.connect("database/foodie.db")

    for restaurant in restaurants:
        conn.execute(
            """INSERT OR IGNORE INTO restaurants
            (id, name, category, rating) VALUES (?, ?, ?, ?)""",
            (restaurant["id"], restaurant["name"],
             restaurant["category"], restaurant["rating"])
        )

    for restaurant_id, items in menus.items():
        for item in items:
            conn.execute(
                """INSERT OR IGNORE INTO menu_items
                (id, restaurant_id, name, description, price)
                VALUES (?, ?, ?, ?, ?)""",
                (item["id"], restaurant_id, item["name"],
                 item["description"], item["price"])
            )

    conn.commit()
    conn.close()


save_restaurants_and_menus()

def find_item(item_id):
    for menu_items in menus.values():
        for item in menu_items:
            if item["id"] == item_id:
                return item
    return None

@app.route("/")
def home():
    return render_template("index.html", restaurants=restaurants)

@app.route("/menu/<int:restaurant_id>")
def menu(restaurant_id):
    restaurant = next((r for r in restaurants if r["id"] == restaurant_id), None)

    if not restaurant:
        return "Restaurant not found", 404

    return render_template(
        "menu.html",
        restaurant=restaurant,
        items=menus[restaurant_id]
    )

@app.route("/add_to_cart/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    item = find_item(item_id)

    if not item:
        return "Food item not found", 404

    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1

    session["cart"] = cart
    return redirect(request.referrer or url_for("home"))

@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    cart_items = []
    total = 0

    for item_id, quantity in cart.items():
        item = find_item(int(item_id))

        if item:
            subtotal = item["price"] * quantity
            cart_items.append({
                **item,
                "quantity": quantity,
                "subtotal": subtotal
            })
            total += subtotal

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )

@app.route("/update_cart/<int:item_id>", methods=["POST"])
def update_cart(item_id):
    cart = session.get("cart", {})
    key = str(item_id)
    action = request.form.get("action")

    if key in cart:
        if action == "remove":
            cart.pop(key)
        elif action == "update":
            try:
                quantity = int(request.form.get("quantity", 1))
                if quantity > 0:
                    cart[key] = min(quantity, 99)
                else:
                    cart.pop(key)
            except ValueError:
                pass

    session["cart"] = cart
    return redirect(url_for("view_cart"))

@app.route("/place_order", methods=["POST"])

@app.route("/place_order", methods=["POST"])
def place_order():
    cart = session.get("cart", {})

    if not cart:
        return redirect(url_for("view_cart"))

    order_items = []
    total = 0

    for item_id, quantity in cart.items():
        item = find_item(int(item_id))

        if item:
            subtotal = item["price"] * quantity
            order_items.append({
                **item,
                "quantity": quantity,
                "subtotal": subtotal
            })
            total += subtotal

    if not order_items:
        return redirect(url_for("view_cart"))

    order_id = str(uuid.uuid4())[:8].upper()

    order = {
        "order_id": order_id,
        "items": order_items,
        "total": total,
        "status": "Order Placed",
        "payment_status": "Pending",
        "payment_id": None,
        "delivery_person": "Not Assigned",
        "delivery_status": "Waiting for Assignment"
    }

    conn = sqlite3.connect("database/foodie.db")

    conn.execute(
        "INSERT INTO orders (order_id, user_id, total, status) VALUES (?, ?, ?, ?)",
        (order_id, session.get("user_id"), total, "Order Placed")
    )

    for item in order_items:
        conn.execute("""
            INSERT INTO order_items
            (order_id, item_id, item_name, price, quantity, subtotal)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            order_id, item["id"], item["name"],
            item["price"], item["quantity"], item["subtotal"]
        ))

    conn.execute("""
        INSERT INTO payments (order_id, payment_status)
        VALUES (?, ?)
    """, (order_id, "Pending"))

    conn.execute("""
        INSERT INTO deliveries (order_id, delivery_person, delivery_status)
        VALUES (?, ?, ?)
    """, (order_id, "Not Assigned", "Waiting for Assignment"))

    conn.commit()
    conn.close()

    orders = session.get("orders", [])
    orders.append(order)
    session["orders"] = orders
    session["cart"] = {}

    return render_template("order_confirmation.html", order=order)



@app.route("/orders")
def orders():
    return render_template(
        "orders.html",
        orders=session.get("orders", [])
    )

@app.route("/pay/<order_id>", methods=["POST"])

def make_payment(order_id):
    orders_list = session.get("orders", [])
    action = request.form.get("action")

    order = next(
        (o for o in orders_list if o["order_id"] == order_id),
        None
    )

    if not order:
        return "Order not found", 404

    if order["payment_status"] == "Successful":
        return "Payment already completed", 400

    if action == "success":
        payment_status = "Successful"
        order_status = "Confirmed"
    elif action == "failure":
        payment_status = "Failed"
        order_status = "Payment Failed"
    else:
        return "Invalid payment option", 400

    payment_id = "PAY-" + str(uuid.uuid4())[:8].upper()

    order["payment_status"] = payment_status
    order["status"] = order_status
    order["payment_id"] = payment_id

    conn = sqlite3.connect("database/foodie.db")

    conn.execute("""
        UPDATE payments
        SET payment_id = ?, payment_status = ?
        WHERE order_id = ?
    """, (payment_id, payment_status, order_id))

    conn.execute("""
        UPDATE orders
        SET status = ?
        WHERE order_id = ?
    """, (order_status, order_id))

    conn.commit()
    conn.close()

    session["orders"] = orders_list

    return render_template(
        "order_confirmation.html",
        order=order
    )



@app.route("/track_order/<order_id>")
def track_order_details(order_id):
    orders_list = session.get("orders", [])

    order = next(
        (o for o in orders_list if o["order_id"] == order_id),
        None
    )

    if not order:
        return "Order not found", 404

    return render_template("tracking.html", order=order)

@app.route("/delivery/<order_id>", methods=["GET", "POST"])
def manage_delivery(order_id):
    orders_list = session.get("orders", [])

    order = next(
        (o for o in orders_list if o["order_id"] == order_id),
        None
    )

    if not order:
        return "Order not found", 404

    if request.method == "POST":
        order["delivery_person"] = request.form.get("delivery_person")
        order["delivery_status"] = request.form.get("delivery_status")

        session["orders"] = orders_list

        return redirect(url_for("manage_delivery", order_id=order_id))

    return render_template("delivery.html", order=order)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        try:
            conn = sqlite3.connect("database/foodie.db")
            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            return "Email already registered!"

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database/foodie.db")
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            return redirect(url_for("home"))

        return "Invalid email or password!"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
