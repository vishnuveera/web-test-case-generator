"""Flask API for generating test cases from structured feature input.

Document retrieval is intentionally kept outside this API: the historical
DB/Eureka integration depended on modules and deployment configuration that
are not part of this repository.
"""
import logging
import os
import tempfile

from flask import Flask, jsonify, request

logger = logging.getLogger(__name__)


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_REQUEST_BYTES", 5 * 1024 * 1024))

    @app.get("/health")
    @app.get("/info")
    def health():
        return jsonify({"status": "ok", "service": "web-test-case-generator"})

    @app.post("/api/v1/test-cases")
    @app.post("/testcase-gen-using-llm/<int:app_id>")
    def generate_test_cases(app_id=None):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Request body must be a JSON object"}), 400

        required = ("featureName", "chunks")
        missing = [key for key in required if key not in payload]
        if missing:
            return jsonify({"error": "Missing required fields", "fields": missing}), 400

        if not isinstance(payload.get("chunks"), list) or not payload["chunks"]:
            return jsonify({"error": "'chunks' must be a non-empty array"}), 400

        if not isinstance(payload.get("featureName"), str) or not payload["featureName"].strip():
            return jsonify({"error": "'featureName' must be a non-empty string"}), 400

        try:
            from web_testcase_gen.pipeline import generate_test_cases
            result = generate_test_cases(payload)
            return jsonify(result), 200
        except (ValueError, RuntimeError) as exc:
            logger.warning("Test-case generation rejected: %s", exc)
            return jsonify({"error": str(exc)}), 422
        except Exception:
            logger.exception("Test-case generation failed")
            return jsonify({"error": "Test-case generation failed; check server logs"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=False,
    )
