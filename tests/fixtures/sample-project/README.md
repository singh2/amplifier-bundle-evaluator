# Sample Project Fixture

This is a minimal Amplifier project used as the end-to-end test target for the
Evaluator bundle. The "system under test" is `synthetic-sut.yaml`, a tiny recipe
that emits deterministic markdown output for every scenario. This makes the
fixture suitable for assertions: same scenario in → same output → same scores.

Used by:
- `tests/test_integration_facade.py` — end-to-end facade test
- `tests/test_experiment_matrix.py` — matrix reproducibility test (Task 33b)
