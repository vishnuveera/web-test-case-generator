# AI-Powered Web Test Case Generator

An LLM-assisted Python application that extracts feature context from requirement documents and generates structured test scenarios and test cases.

## Current implementation status

The repository contains extraction and generation modules, a Flask API, and automated CI tests. The original Flask entry point depended on external packages and service configuration absent from this repository (legacy document-extraction/controller packages, Eureka registration, and deployment-specific configuration). Those unavailable integrations have **not** been recreated by guessing.

The supported API accepts the structured feature payload produced by the repository's document feature-extraction stage. Database-backed document retrieval and the old Eureka/service-discovery integration are not part of this self-contained API path.

## Pipeline

1. `FeatureExtraction` processes supported requirement documents and creates feature chunks.
2. `FieldAndConstraintsExtraction` identifies fields, constraints, and business rules.
3. `TestScenarioGeneration` generates test scenarios.
4. `TestCaseGeneration` expands scenarios into detailed test cases.
5. Flask returns generated scenarios and test cases as JSON.

LLM-backed stages require valid Azure OpenAI configuration. Health and request-validation endpoints do not require cloud credentials.

## Run locally

Python 3.11 is used in CI.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set the Azure settings used by `web_testcase_gen.llm.llm_utils` in your environment. For local API-key authentication, set `DEPLOYMENT_ENV=local`, `GPT_LLM_API_KEY`, `GPT_LLM_API_VERSION`, `GPT_LLM_ENDPOINTS`, and `GPT_MODEL_NAME`. Production managed-identity authentication requires the appropriate Azure identity and endpoint configuration.

Start the API:

```bash
PYTHONPATH=src python -m web_testcase_gen.api.Flask_app
```

Health check: `GET http://127.0.0.1:5000/health`

## Generate test cases

Send a JSON object containing feature extraction output (at minimum `featureName` and a non-empty `chunks` array) to `POST /api/v1/test-cases`.

Example:

```json
{
  "featureName": "User Login",
  "description": "Allow registered users to sign in.",
  "category": "Authentication",
  "chunks": [
    {"text": "Registered users can sign in with a username and password."}
  ],
  "associatedImages": [],
  "businessRules": [
    "Valid credentials grant access.",
    "Invalid credentials must not grant access."
  ]
}
```

The response contains `featureName`, `scenarios`, and `testCases`. The compatibility route `POST /testcase-gen-using-llm/<app_id>` accepts the same JSON body; it does not query the old document database.

## Tests

```bash
PYTHONPATH=src python -m pytest -q
```

GitHub Actions runs dependency installation, Python compilation, and automated tests. These checks validate the API contract and mocked orchestration; they do not call Azure OpenAI or verify a live PostgreSQL/document-store integration.

## Security

Never commit credentials, database passwords, document-decryption keys, or tokens. Configure secrets through the deployment environment. Credentials previously committed to public Git history must be rotated; removing them from current source does not invalidate historical copies.

## Repository structure

```text
src/web_testcase_gen/
├── api/          # Flask API
├── database/     # Legacy PostgreSQL document retrieval helper
├── extraction/   # Document and field/constraint extraction
├── generation/   # Scenario and test-case generation
├── llm/          # Azure OpenAI client utilities
└── pipeline.py   # Pipeline orchestration

docs/             # Architecture and prompting documentation
examples/         # Synthetic input and illustrative output
tests/            # Automated tests
```
