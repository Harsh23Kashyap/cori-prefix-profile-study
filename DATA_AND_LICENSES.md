# Data and licenses: study-021

## Our code and text

MIT (`LICENSE`): `src/`, `scripts/`, `tests/`, `validate/`, `website/` sources and the written records.

## The paper

arXiv 2101.07200v1 (IPDPS 2021). The PDF, LaTeX source and figures are kept in `private/papers/` only and are not redistributed. The public files quote numbers from the paper and link to it.

## Traces and the authors' simulator

- Source: https://github.com/GTkernel/cori-sim at commit ca2ef928b3e0706a64527ccf104510d85ec71415, the 9 Pin traces in `traces/pin_traces/`.
- License: none found in the repository. The clone and a private Python 3 port stay in `private/code/` and are not redistributed. The public simulator in `src/cori_repro/` was written fresh and contains no code from cori-sim.
- `FEASIBILITY.md` lists the sha256 of every trace, so anyone who clones the repository can check the files.
- `results/` holds outputs computed from the traces: runtimes, reuse histograms, dominant reuse, candidate periods, trial counts and the trace sha256. It holds no trace content. Harsh decides before the public release whether these derived outputs may be published, given that the trace repository has no license.

## Python environment

Locked in `environment/uv.lock`, installed by `uv sync --frozen`, not committed as source:

- Python 3.12, PSF License.
- numpy 2.5.5, BSD 3-Clause License.
- pytest 9.2.0, MIT License (tests only).
- uv, MIT or Apache License 2.0, used as the installer only.

## Site build tools

Vite 7.3.8 (MIT) and TypeScript 5.9.3 (Apache License 2.0), installed by `npm ci` in `website/`. The page names system fonts (Seravek, PT Mono) in its CSS and ships no font files.

## Design method

unslop by Damir Sokolovsky, CC BY 4.0, used as a review method only (see `THIRD_PARTY_NOTICES.md`).
