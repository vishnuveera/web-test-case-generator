# Architecture

## Supported API workflow

The self-contained API accepts structured feature data produced by the repository's document feature extraction stage. It does not attempt historical database retrieval or Eureka service registration because the original controller and deployment packages/configuration are not present in this repository.

```mermaid
flowchart TD
    A[Requirement document]
    B[FeatureExtraction]
    C[Structured feature chunks]
    D[Flask API]
    E[Field and constraint extraction]
    F[Test scenario generation]
    G[Test case generation]
    H[JSON response]
    L[Azure OpenAI client]

    A --> B --> C --> D --> E --> F --> G --> H
    L -. LLM requests .-> B
    L -. LLM requests .-> E
    L -. LLM requests .-> F
    L -. LLM requests .-> G
```

## API contract

- `GET /health` and `GET /info`: process health.
- `POST /api/v1/test-cases`: accepts a JSON object with a non-empty `featureName` and non-empty `chunks` array, plus optional `description`, `category`, `associatedImages`, and `businessRules`.
- `POST /testcase-gen-using-llm/<app_id>`: compatibility URL using the same structured JSON body. The path parameter is retained for client compatibility and is not used for database lookup.

The pipeline executes field/constraint extraction, scenario generation, and test-case generation. Azure credentials are required only when an LLM-backed operation is executed.

## Deliberately excluded legacy integration

The previous Flask file imported external modules for document extraction, a controller, global variables, configuration, and Eureka registration. Those source packages/configuration were absent from the repository. The new API does not claim to restore that DB-driven flow. The PostgreSQL helper remains isolated and is not called by the supported API.

## Verification boundaries

CI checks imports, Python compilation, request validation, health response, and delegation to the pipeline with the pipeline mocked. It does not verify Azure model responses, real PDF/DOCX processing, PostgreSQL access, managed identity, or production deployment.
