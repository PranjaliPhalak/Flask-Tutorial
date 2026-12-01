from flask import Flask
from pymongo import MongoClient

app = Flask(__name__)

client = MongoClient("mongodb://localhost:27017") 

client.admin.command('ping')  # Check if the connection is successful

print("MDB connection successful!")

db = client['flask_db']
users_collection = db["users"]

@app.route("/")
def home():
    return "Flask is working !"

@app.route("/add-user")
def add_user():
    user = {"name": "Pranjal", 
            "email": "pranjal@example.com",
            "age": 29}

    result = users_collection.insert_one(user)
    return {
        "message": "User Inserted Successfully !",
        "id": str(result.inserted_id)
    }

if __name__ == "__main__":
    app.run(debug=True)