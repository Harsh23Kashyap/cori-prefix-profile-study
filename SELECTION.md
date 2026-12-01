# Paper selection: study-021

Chosen paper: Cori, "Tuning the Frequency of Periodic Data Movements over Hybrid Memory Systems" (arXiv 2101.07200v1; IPDPS 2021 under the title "Cori: Dancing to the Right Beat of Periodic Data Movements over Hybrid Memory Systems").

## How the shortlist was built

Speed rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate with pip or npm code, public data and a primary experiment under 30 minutes on a CPU.

- Pre-screen: there is no file at `tracker/eligibility/ada-gavrilovska-georgia-tech.json` (checked 2026-12-01; that folder holds 10 files, none for her). Nothing to verify.
- Considered first: the paper on Harsh's sheet. She did not name or offer a paper.
- Second: the arXiv author query `au:Gavrilovska` returned 28 entries, 20 of them hers (the other 8 are by Liljana Gavrilovska). Judged by title and arXiv comment only (not scored), most target persistent or computational memory, GPU inference, XR or cloud gaming, or secure computation, and none of those fits a CPU-only laptop. I grepped the arXiv source bundles of 8 of the 20 for code links and took the first whose code is a CPU-only Python simulator.

## Candidate 1: Client Availability in Federated Learning: It Matters!

- Venue and year: 5th Workshop on Machine Learning and Systems (EuroMLSys), 2025, pages 114 to 121. DOI https://doi.org/10.1145/3721146.3721964
- Authors and affiliations (OpenAlex record): Dhruv Garg (Georgia Tech), Debopam Sanyal (Georgia Tech), Myungjin Lee (Cisco Systems), Alexey Tumanov (Georgia Tech), Ada Gavrilovska (Georgia Tech). She is last author of 5.
- Open access: OpenAlex lists it as open access (hybrid) at the DOI. The ACM Digital Library blocks scripts, so the PDF was not opened.
- Code and license: no code link found. The follow-up preprint from the same group, arXiv 2607.06979v1 (FeLiX, CC BY 4.0), cites this paper as prior work and describes its own implementation as "to-be-open-sourced plugins to Flame" (04-implementation.tex, line 30).
- Data and license: the follow-up preprint uses CIFAR-10 and Google Speech plus availability traces; data licenses not checked because the gate failed first.
- Feasibility gate: authorship pass; access not checked (paper unopened); artifact FAIL (no released code); data, compute fit and scale not checked.
- Substance scores (my judgment): scientific value 18 of 30, centrality 15 of 25 (edge learning sits inside her stated edge-computing area, but memory-centric systems are closer to her core), headroom 12 of 20, scale invariance 6 of 15 (federated training at small scale may hide availability effects), application and fit 6 of 10. Total 57 of 100. Gate failed, so not eligible.

## Candidate 2: Cori

- Venue and year: arXiv 2101.07200v1 (January 2021, 10 pages); the repository README gives the venue as IPDPS 2021.
- Authors and affiliations (paper author block): Thaleia Dimitra Doudali (Georgia Institute of Technology), Daniel Zahka (Georgia Institute of Technology), Ada Gavrilovska (Georgia Institute of Technology). She is last author of 3.
- Open access: https://arxiv.org/abs/2101.07200v1, arXiv non-exclusive distribution license 1.0. PDF sha256 1d73356716b21491bfe221637caf415fca3ef716ac5b76ff85db0ba5cb4dd0af.
- Code and license: https://github.com/GTkernel/cori-sim, commit ca2ef928b3e0706a64527ccf104510d85ec71415 (2022-03-22). There is no LICENSE file and no license or copyright text in the sources. The code therefore stays in `private/`; public files must reimplement the mechanism.
- Data and license: 9 Intel Pin memory traces ship in the same repository (`traces/pin_traces/`, 83 MB, 6,298,331 requests in total, 519,614 to 1,116,986 requests and 422 to 2,208 distinct 4 KB pages per trace). They carry no license either, so they stay in `private/` and only derived numbers are published. Regenerating them would need Pin and the benchmark builds, which this package will not do.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass for private use. About 445 lines of Python, numpy only, no compile step. It is Python 2 code: 3 bare `print` statements, and `from profile import *` in `sim/perf_model.py` line 2, which under Python 3 would load the standard-library `profile` module. A private port is needed.
  - Data: pass for private use (released traces).
  - Compute fit: pass. The runtime is a deterministic model computed from the trace (`sim/perf_model.py` lines 58 to 74), not a wall-clock measurement, so machine load does not change results.
  - Scale: the released traces are the paper's own inputs, so the experiment runs at full trace scale. Risk: the LRU list scan in `sim/memory.py` lines 90 to 95 costs one pass over all pages per request. My estimate (not measured) is minutes per simulation for the larger traces. An exhaustive sweep of period lengths with the original code would therefore take hours. Keeping the primary experiment under 30 minutes needs a vectorized reimplementation, a coarser sweep, or both. Runtime is unrun until measured.
- Substance scores (my judgment): scientific value 20 of 30 (every periodic page scheduler has this setting, and the paper gives a cheap rule for it), centrality 22 of 25 (memory-centric computing is her stated focus; her group's GTkernel repository), headroom 15 of 20 (the paper admits sensitivity to reuse granularity, leaves the stopping rule open and does not give the baseline step), scale invariance 12 of 15 (simulated time is counted in requests, and the released traces are full size), application and fit 8 of 10 (tiered memory matters again with CXL; a simulator Harsh can read end to end). Total 77 of 100.

## Chosen paper and why

Cori is selected. Candidate 1 failed the artifact gate. Cori is the first candidate that passes: CPU-only Python with numpy, released public traces, and a simulated runtime model that avoids wall-clock timing. The result to reproduce is the simulation comparison in Section V.A and V.B: Fig. 1 and Fig. 5 (a) to (c). For 9 traces, 2 page schedulers and a 20%:80% fast-to-slow capacity split, they compare Cori's number of tuning trials and its slowdown from the best period length against step-function baselines. The Optane hardware validation (Section V.C, Fig. 6) is out of scope because it needs Optane memory and a kernel module.
