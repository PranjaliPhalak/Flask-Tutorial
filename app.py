from flask import Flask, json,request, jsonify   
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

load_dotenv()

app = Flask(__name__)
# Configure the database connection
DB_USERNAME = os.getenv('DB_USERNAME')
DB_PASSWORD = quote_plus(os.getenv('DB_PASSWORD')) 
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
print(f"DB_PASSWORD: {DB_PASSWORD}")


# Mysql connection string (URL)
DATABASE_URL = (
    f"mysql+pymysql://"
    f"{DB_USERNAME}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# print(f"Database URI: {DATABASE_URL}")  # Debugging line to print the database URI

app.config["SQLALCHEMY_DATABASE_URI"]= DATABASE_URL
# print(f"SQLALCHEMY_DATABASE_URI: {app.config['SQLALCHEMY_DATABASE_URI']}")  # Debugging line to print the SQLAlchemy database URI

db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key = True
    )
    name = db.Column(
        db.String(100),
        nullable=False
    )
    email = db.Column(
        db.String(120),
        nullable=False
    )
    age = db.Column(
        db.Integer
    )

    orders = db.relationship("Order", backref="user", lazy=True)

class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(
        db.Integer,
        primary_key=True
    )
    product_name = db.Column(
    db.String(100),
    nullable=False
    ) 
    amount = db.Column(
        db.Float,
        nullable=False
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

@app.route('/')
def home():
    return "Flask + MySQL connection is working! "


# @app.route("/where-am-i")
# def where_am_i():
#     res = db.session.execute(text("SELECT DATABASE(), @@port, @@hostname, @@datadir")).fetchone()
#     return jsonify({
#         "database": res[0],
#         "port": res[1],
#         "hostname": res[2],
#         "datadir": res[3]
#     })

@app.route("/user",methods=["POST"])
def create_user():

    data = request.get_json(silent=True)
    # print(f"Received data: {data}")  # Debugging line to print the received data

    name = data.get("name")
    email = data.get("email")
    age = data.get("age")

    user = User(
        name=name,
        email=email,
        age=age
    )
    # print(f"Creating user: {user.name}")  # Debugging line to print the user object

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "User created successfully", 
        "user_id": user.id
    }), 201


@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json()

    product = data.get("product")
    amount = data.get("amount")
    user_id = data.get("user_id")

    orders = Order(
        product_name=product,  # Corrected
        amount=amount,
        user_id=user_id
    )

    db.session.add(orders)
    db.session.commit()

    return jsonify({
        "message": "Order created successfully",
        "order_id": orders.id
    }), 201



@app.route("/users/<int:user_id>/orders", methods=["GET"])
def get_user_orders(user_id):
    user=db.get_or_404(User, user_id)
    orders = user.orders
    orders_data = []
    for order in orders:
        orders_data.append({
            "id": order.id,
            "product_name": order.product_name,
            "amount": order.amount
        })
    return jsonify({
        "user": user.name,
        "orders": orders_data
    }), 200




# @app.route("/db-test")
# def db_test():
#         # Execute a simple query to test the database connection
#         result = db.session.execute(text("SELECT 1"))
#         value = result.scalar()
#         return f"MySQL connected Fine ! Result: {value}"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create tables if they don't exist
    app.run(debug=True)
