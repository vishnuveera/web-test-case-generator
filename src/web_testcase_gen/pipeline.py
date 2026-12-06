"""Orchestration for the repository's implemented test-generation stages."""
import os
import tempfile


def generate_test_cases(feature_data):
    """Run field/constraint extraction, scenario generation and test generation.

    Input is the structured feature object produced by FeatureExtraction.main:
    featureName, chunks, and optional description, category, associatedImages.
    """
    if not isinstance(feature_data, dict):
        raise ValueError("feature_data must be a JSON object")

    feature_name = feature_data.get("featureName")
    chunks = feature_data.get("chunks")
    if not isinstance(feature_name, str) or not feature_name.strip():
        raise ValueError("featureName must be a non-empty string")
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("chunks must be a non-empty array")

    feature = dict(feature_data)
    feature.setdefault("associatedImages", [])
    feature.setdefault("businessRules", [])

    with tempfile.TemporaryDirectory(prefix="web-testcase-gen-") as output_dir:
        from web_testcase_gen.extraction import FieldAndConstraintsExtraction
        from web_testcase_gen.generation import TestScenarioGeneration
        from web_testcase_gen.generation import TestCaseGeneration

        extracted = FieldAndConstraintsExtraction.main(feature, output_dir)
        if not isinstance(extracted, dict):
            raise RuntimeError("Field/constraint extraction returned an invalid result")

        scenarios = TestScenarioGeneration.main(extracted)
        if not isinstance(scenarios, dict) or not isinstance(scenarios.get("scenarios"), list):
            raise RuntimeError("Scenario generation returned an invalid result")

        test_cases = TestCaseGeneration.main(scenarios)
        return {
            "featureName": feature_name,
            "scenarios": scenarios.get("scenarios", []),
            "testCases": test_cases,
        }
