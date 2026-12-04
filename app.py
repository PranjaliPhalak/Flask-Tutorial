from flask import Flask,request,jsonify
from pymongo import MongoClient
from bson import ObjectId

app = Flask(__name__)

client = MongoClient("mongodb://localhost:27017")

client.admin.command("ping")

print("MD connected Successfully !")

db = client['flask_db']
users_collection = db["users"]

@app.route("/")
def home():
    return "Flask is working !"

@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()
    results = users_collection.insert_one(data)
    return jsonify({
        "message":"User Created Successfully !",
        "id": str(results.inserted_id)
    }),201

@app.route("/users/bulk", methods=["POST"])
def create_user_bulk():
    data = request.get_json()
    result = users_collection.insert_many(data)
    ids = [str(user_id) for user_id in result.inserted_ids]
    return jsonify({
        "message":"User Created Successfully !",
        "id": ids
    }),201

@app.route("/users", methods=["GET"])
def get_users():
    users = users_collection.find()
    users_data= []
    for user in users:
        users_data.append({
            "id":str(user["_id"]),
            "name":user["name"],
            "email":user["email"],
            "age":user["age"]
        })
    return jsonify(users_data)

@app.route("/users/first", methods=["GET"])
def get_first_users():
    user = users_collection.find_one()

    if user is None:
        return jsonify({
            "message":"User not found"
        }),404
    
    return jsonify({
        "id":str(user["_id"]),
        "name":user["name"],
        "email":user["email"],
        "age":user["age"]
    })

@app.route("/users/<user_id>", methods=["GET"])
def get_id_users(user_id):
    user = users_collection.find_one({
        "_id":ObjectId(user_id)
    })

    if user is None:
        return jsonify({
            "message":"User not found"
        }),404
    
    return jsonify({
        "id":str(user["_id"]),
        "name":user["name"],
        "email":user["email"],
        "age":user["age"]
    })

@app.route("/users/<user_id>", methods=["PUT"])
def update_user(user_id):
    user_id = ObjectId(user_id)
    data = request.get_json()

    result = users_collection.update_one(
        {"_id":user_id},
        {
            "$set":{
                "name": data.get("name"),
                "email": data.get("email"),
                "age": data.get("age"),
            }
        }
    )

    if result.matched_count == 0:
        return jsonify({
            "message":"User Not found"
        }),404

    return jsonify({
        "message":"User Updated Successfully !"
    })

@app.route("/users/<user_id>", methods=["PATCH"])
def update_user_patch(user_id):
    user_id = ObjectId(user_id)
    data = request.get_json()

    update_data = {}

    if "name" in data:
        update_data["name"]= data["name"]

    if "email" in data:
        update_data["email"]= data["email"]

    if "age" in data:
        update_data["age"]= data["age"]

    if not update_data:
        return jsonify({
            "message":"No data provided for update"
        }),400

    result = users_collection.update_one(
        {"_id":user_id},
        {
            "$set":update_data
        }
    )

    if result.matched_count == 0:
        return jsonify({
            "message":"User Not found"
        }),404

    return jsonify({
        "message":"User Updated Successfully !"
    })


@app.route("/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    user_id = ObjectId(user_id)

    result = users_collection.delete_many({
        "age":{
            "$lt":18
        }
    })
    if result.deleted_count == 0:
        return jsonify({
            "message":"User not found"
        }),404
    return jsonify({
        "message":"User deleted successfully !"
    })

@app.route("/users/search", methods=["GET"])
def search_users():
    city = request.args.get("city")
    users = users_collection.find({
        # mongodb--user search city vise
        "city":city    
    })

    #----> $gt---greater than  
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "age":{"$gt":25}    
    # })
 
    #  ---->$ne--not equal 
    #  city = request.args.get("city")
    # users = users_collection.find({
    #     "city":{
    #         "$ne":"Pune"
    #     }   
    # })        


    # --->$in ----- means or -- jis user ki city pune or Thane hai us users ko display karega
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "city":{
    #         "$in"=["Pune", "Thane"]
    #     }   
    # })

    #  --->$nin -- jis user ki city pune or Thane nahi hai us users ko display karega
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "city":{
    #         "$nin"=["Pune", "Thane"]
    #     }   
    # })

    # $and -- jis user ki city pune or Thane nahi hai us users ko display karega
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "$and":[
    #         {"city":"Pune"},
    #         {"age":{"$gt":25}}
    #     ]
    # })

    # --->age > 25 and city pune 
    # city = request.args.get("city")
    # users = users_collection.find({  
    #    "$and":[
    #        {
    #            "age":{
    #                  "$gte":25
    #            }
    #            },{
    #                "city":"Pune"
    #            }
    #    ]   
    # })
    
    # suppose apke kuch document (user data) me phone ki field hai or kuch document me kuch bhi nhi ahe
    # $exists -- agar phone field exist karta hai to usko display karega
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "phone":{
    #         "$exists":True
    #     }
    # })

    # $regex and $options -- agar user ka name me "a" hai to usko display karega
    # $options -- agar user ka name me "a" hai to usko display karega case insensitive (uppercase aur lowercase letters ka difference ignore karega.)
    # city = request.args.get("city")
    # users = users_collection.find({
    #     "name":{
    #         "$regex":"te",
    #         "$options":"i"
    #     }
    # })
    
    # Search API
    # search = request.args.get("search", "")
    # users = users_collection.find({
    #     "name":{
    #         "$regex":search,
    #         "$options":"i"
    #     }
    # })

    user_data = []
    for user in users:
        user_data.append({
            "id":str(user['_id']),
            "name":user["name"],
            "age":user["age"],
            "city":user["city"],
        })
    return jsonify(user_data)

# Dynamic age filter API---base of query parameter aap query kar sakte ho
@app.route("/users/filter", methods=["GET"])
def filter_users():
    min_age = request.args.get("min_age",type=int)
    users = users_collection.find({
       "age":{
            "$gte":min_age
       }
    })
    user_data = []
    for user in users:
        user_data.append({
            "id":str(user['_id']),
            "name":user["name"],
            "age":user["age"],
            "city":user["city"],
        })
    return jsonify(user_data)

if __name__ == "__main__":
    app.run(debug=True)