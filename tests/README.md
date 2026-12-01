# tests

`test_cori_repro.py` has 7 test functions (14 cases with parameters): the simulator against a loop reference, trace loading, the reuse histogram, the candidate rule, the runner's seal check and refusal to overwrite, the verdict rules, and the analysis end to end on synthetic units. From the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

Expected: `14 passed`.
