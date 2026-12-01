# validate

Standard library only; neither script imports the simulator.

- `validate_extension.py [run folder] [output]`: recomputes the primary endpoint, the counts and both arms' slowdowns from the raw unit files, checks identities and splits against `PROTOCOL.md` and `FEASIBILITY.md`, and plants 13 corruptions that must be rejected. On `results/extension`: `200 of 200 checks ok; 13 of 13 corruptions rejected; passed=True`.
- `compare_rerun.py [first] [second] [output]`: compares two run folders with timings and folder paths excluded. On `results/extension` and `results/extension-rerun`: `matched=True; 10 comparisons; 8 of 8 JSON files byte identical; 0 differences`.

Give an output path outside `results/` when rerunning them, so the recorded outputs stay as they are.
