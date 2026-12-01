# Third-party notices

## unslop (design review method)

The site's visual review followed unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://x.com/heydamir), licensed under Creative Commons Attribution 4.0 International (CC BY 4.0), read at commit 620163e. The review used its nine passes and its list of signs (`references/signs.md`). No unslop text, code or image is copied into the site; `website/UNSLOP_REVIEW.md` records what the review found and changed.

## Build tools for website/

- Vite 7.3.8, MIT License. The built script includes Vite's small module-preload helper, which stays under the MIT License.
- TypeScript 5.9.3, Apache License 2.0, used for type checking only.

Both are installed by `npm install` in `website/` and are not committed as source.

## Python packages for the simulator and tests

- numpy 2.5.5, BSD 3-Clause License, used by `src/cori_repro/`.
- pytest 9.2.0, MIT License, used by `tests/` only.
- uv, MIT or Apache License 2.0, used to install the locked environment.

All three are installed from `environment/uv.lock` by `uv sync --frozen` and are not committed as source.

## Not redistributed

The authors' cori-sim repository (simulator and Pin traces) has no license. It was used only inside `private/` and nothing from it is published; the public simulator in `src/cori_repro/` was written fresh.
