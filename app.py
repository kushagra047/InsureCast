import logging
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from src.predict import load_pipeline, predict_cost
from src.validation import validate_prediction_input

ROOT = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


def create_app(model_path: str | Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    artifact_path = Path(model_path) if model_path else ROOT / "models/insurance_cost_pipeline.joblib"
    try:
        app.config["PREDICTION_MODEL"] = load_pipeline(artifact_path)
    except FileNotFoundError:
        app.config["PREDICTION_MODEL"] = None
        logger.warning("Model artifact is unavailable; prediction API will return 503.")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            status="ok",
            model_loaded=app.config["PREDICTION_MODEL"] is not None,
        )

    @app.post("/api/predict")
    def predict():
        model = app.config["PREDICTION_MODEL"]
        if model is None:
            return jsonify(error="Prediction model is unavailable. Train the model first."), 503

        if not request.is_json:
            return jsonify(errors={"body": "Content-Type must be application/json."}), 400
        payload = request.get_json(silent=True)
        features, errors = validate_prediction_input(payload)
        if errors:
            return jsonify(errors=errors), 400

        try:
            predicted_cost = predict_cost(model, features)
        except (ValueError, TypeError, FloatingPointError):
            logger.exception("Prediction failed.")
            return jsonify(error="Prediction failed. Please try again later."), 500
        return jsonify(predicted_cost=round(predicted_cost, 2), currency="USD")

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error="The requested resource was not found."), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify(error="The requested method is not allowed."), 405

    @app.errorhandler(413)
    def payload_too_large(_error):
        return jsonify(error="Request body exceeds the 16 KB limit."), 413

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify(error="An unexpected server error occurred."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="localhost", port=int(os.environ.get("PORT", "5001")))
