import json
from unittest.mock import patch

from web_testcase_gen.api.Flask_app import create_app


def test_health_endpoint():
    response = create_app().test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_generation_rejects_non_json():
    response = create_app().test_client().post(
        "/api/v1/test-cases", data="not-json", content_type="text/plain"
    )
    assert response.status_code == 400


def test_generation_validates_required_fields():
    response = create_app().test_client().post(
        "/api/v1/test-cases", json={"featureName": "Login"}
    )
    assert response.status_code == 400
    assert "chunks" in response.get_json()["fields"]


def test_generation_calls_pipeline():
    expected = {"featureName": "Login", "scenarios": [], "testCases": []}
    with patch("web_testcase_gen.pipeline.generate_test_cases", return_value=expected):
        response = create_app().test_client().post(
            "/api/v1/test-cases",
            json={"featureName": "Login", "chunks": [{"text": "Login requirement"}]},
        )
    assert response.status_code == 200
    assert response.get_json() == expected
