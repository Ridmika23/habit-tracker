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


if __name__ == "__main__":
    app.run(debug=True)