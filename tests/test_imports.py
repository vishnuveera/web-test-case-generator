"""Import smoke tests for the public application package.

These checks must not require Azure credentials or a live model deployment.
"""
import importlib


MODULES = (
    "web_testcase_gen.extraction.FeatureExtraction",
    "web_testcase_gen.extraction.FieldAndConstraintsExtraction",
    "web_testcase_gen.generation.TestScenarioGeneration",
    "web_testcase_gen.generation.TestCaseGeneration",
)


def test_application_modules_import_without_cloud_credentials():
    for module_name in MODULES:
        importlib.import_module(module_name)
