import numpy as np

from app import create_app


class StubModel:
    def predict(self, _features):
        return np.array([1234.5])


def make_client(model_path=None):
    app = create_app(model_path=model_path)
    app.config["TESTING"] = True
    app.config["PREDICTION_MODEL"] = StubModel() if model_path == "stub" else app.config["PREDICTION_MODEL"]
    return app.test_client()


def test_health_reports_model_state():
    client = make_client(model_path="missing-model.joblib")

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json == {"status": "ok", "model_loaded": False}


def test_valid_prediction_returns_usd():
    client = make_client(model_path="stub")
    payload = {
        "age": 30,
        "sex": "female",
        "bmi": 25.5,
        "children": 1,
        "smoker": "no",
        "region": "northwest",
    }

    response = client.post("/api/predict", json=payload)

    assert response.status_code == 200
    assert response.json == {"predicted_cost": 1234.5, "currency": "USD"}


def test_invalid_input_returns_field_errors():
    client = make_client(model_path="stub")

    response = client.post("/api/predict", json={"age": 17})

    assert response.status_code == 400
    assert "age" in response.json["errors"]
    assert "sex" in response.json["errors"]


def test_missing_model_returns_service_unavailable():
    client = make_client(model_path="missing-model.joblib")

    response = client.post("/api/predict", json={})

    assert response.status_code == 503
    assert "error" in response.json


def test_api_errors_are_json():
    client = make_client(model_path="stub")

    assert client.get("/not-found").status_code == 404
    assert client.get("/not-found").is_json
    assert client.get("/api/predict").status_code == 405
    assert client.get("/api/predict").is_json
