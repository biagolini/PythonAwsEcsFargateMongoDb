import os
from flask import Flask, request, jsonify
from pymongo import MongoClient

app = Flask(__name__)

# MongoDB connection - build from separate components
MONGO_USERNAME = os.getenv('MONGO_USERNAME')
MONGO_PASSWORD = os.getenv('MONGO_PASSWORD')
MONGO_HOST = os.getenv('MONGO_HOST')
MONGO_DATABASE = os.getenv('MONGO_DATABASE', 'sample_mflix')
MONGO_APP_NAME = os.getenv('MONGO_APP_NAME', 'poc-app')

# Validate required environment variables
if not all([MONGO_USERNAME, MONGO_PASSWORD, MONGO_HOST]):
    raise ValueError("MONGO_USERNAME, MONGO_PASSWORD, and MONGO_HOST environment variables are required")

# Build connection string
CONNECTION_STRING = f"mongodb+srv://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}/?retryWrites=true&w=majority&appName={MONGO_APP_NAME}"

client = MongoClient(CONNECTION_STRING)
db = client[MONGO_DATABASE]
movies_collection = db.movies

@app.route('/movies')
def get_movies_by_genre():
    genre = request.args.get('genre')
    if not genre:
        return jsonify({"error": "genre parameter is required"}), 400
    
    try:
        movies = list(movies_collection.find(
            {"genres": genre},
            {"_id": 0}  # Exclude _id field for cleaner JSON
        ).limit(10))
        
        return jsonify({
            "genre": genre,
            "count": len(movies),
            "movies": movies
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health_check():
    try:
        client.admin.command('ping')
        return jsonify({"status": "healthy"})
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)