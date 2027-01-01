# Import necessary libraries
from flask import Flask, request, jsonify
import joblib
import pandas as pd 
import os
import psycopg
from psycopg.types.json import Json
from psycopg_pool import ConnectionPool


# initialize the flask app
app = Flask(__name__)

# Load the model globally
model = None

try:
    model = joblib.load('app/housing_model.pkl')
    print("Model loaded successfully...")

except Exception as e:
    print(f"Error loading model: {e}")

@app.route('/')
def home():
    return "Nigeria Housing Price Predictor is Live!"


@app.route('/health')
def health():
    return {"status": "ok"}


pool = None

def get_pool():
    global pool
    if pool is None:
        new_pool = ConnectionPool(
            kwargs={'host': os.environ['DB_HOST'], 'dbname': 'predictions',
                    'user': 'postgres', 'password': os.environ['DB_PASSWORD'],
                    'connect_timeout': 2},
            min_size=1, max_size=1, timeout=2, open=True,
            check=ConnectionPool.check_connection)
        try:
            with new_pool.connection() as conn:
                conn.execute("""CREATE TABLE IF NOT EXISTS logs (
                    id SERIAL PRIMARY KEY, created_at TIMESTAMPTZ DEFAULT now(),
                    input JSONB, prediction DOUBLE PRECISION)""")
        except Exception:
            new_pool.close()
            raise
        pool = new_pool
    return pool

def log_prediction(data, prediction):
    if not os.environ.get('DB_HOST'):
        return
    try:
        with get_pool().connection() as conn:
            conn.execute("INSERT INTO logs (input, prediction) VALUES (%s, %s)",
                         (Json(data), float(prediction)))
    except Exception as e:
        print(f"Logging failed: {e}", flush=True)


# The API aspect
@app.route('/predict', methods=['POST'])
def predict():
    # check if model is loaded
    if not model:
        return jsonify({'error':'Model is not loaded'}), 500

    try:

        # Get JSON data from the request
        data = request.get_json()
        # Convert to Dataframe
        input_df = pd.DataFrame([data])
        # make prediction
        prediction = model.predict(input_df)[0]
        log_prediction(data, prediction) 
        # return JSON response
        return jsonify({
            'prediction': prediction,
            'message' : "Success"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/ready')
def ready():
    if model is None:
        return {"status": "model not loaded"}, 503
    return {"status": "ready"}

if __name__ == '__main__':
    # Hugging Face Spaces defaults to port 7860, allows overriding via PORT 
    import os
    port = int(os.environ.get('PORT', 7860))
    app.run(host='0.0.0.0', port=port)