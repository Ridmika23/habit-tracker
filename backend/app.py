from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv
from bson import ObjectId
import os

# Load variables from .env into the environment
load_dotenv()

app = Flask(__name__)
CORS(app)  # allows requests from other origins (like our Flutter app)

# Connect to MongoDB using the connection string from .env
client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("DB_NAME")]
habits_collection = db["habits"]


@app.route("/habits", methods=["GET"])
def get_habits():
    habits = list(habits_collection.find())
    for h in habits:
        h["_id"] = str(h["_id"])  # ObjectId isn't JSON-serializable, convert to string
    return jsonify(habits)

@app.route("/habits", methods=["POST"])
def create_habit():
    data = request.json

    # Validate required fields exist
    if not data or "name" not in data or "frequency" not in data:
        return jsonify({"error": "name and frequency are required"}), 400

    new_habit = {
        "name": data["name"],
        "frequency": data["frequency"],
        "streak": 0
    }

    result = habits_collection.insert_one(new_habit)
    new_habit["_id"] = str(result.inserted_id)

    return jsonify(new_habit), 201

@app.route("/habits/<habit_id>", methods=["PUT"])
def update_habit(habit_id):
    try:
        obj_id = ObjectId(habit_id)
    except Exception:
        return jsonify({"error": "Invalid habit id"}), 400

    result = habits_collection.update_one(
        {"_id": obj_id},
        {"$inc": {"streak": 1}}
    )

    if result.matched_count == 0:
        return jsonify({"error": "Habit not found"}), 404

    updated_habit = habits_collection.find_one({"_id": obj_id})
    updated_habit["_id"] = str(updated_habit["_id"])

    return jsonify(updated_habit), 200

@app.route("/habits/<habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    try:
        obj_id = ObjectId(habit_id)
    except Exception:
        return jsonify({"error": "Invalid habit id"}), 400

    result = habits_collection.delete_one({"_id": obj_id})

    if result.deleted_count == 0:
        return jsonify({"error": "Habit not found"}), 404

    return jsonify({"message": "Habit deleted"}), 200



if __name__ == "__main__":
    app.run(debug=True)