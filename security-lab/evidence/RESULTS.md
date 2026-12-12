# Reproducible security test results

Generated: 2026-12-12T04:19:28.331452+00:00

Local request entry point; synthetic in-memory database; outbound networking blocked.

| ID | Objective | Expected HTTP | Baseline HTTP / result | Hardened HTTP / result |
|---|---|---:|---|---|
| A01 | Valid synthetic login returns a usable exp-bearing JWT | 200 | 200 / Pass | 200 / Pass |
| A02 | Wrong password is rejected | 401 | 401 / Pass | 401 / Pass |
| A03 | Missing JWT is rejected | 401 | 401 / Pass | 401 / Pass |
| A04 | Forged JWT signature is rejected | 401 | 401 / Pass | 401 / Pass |
| A05 | Expired JWT is rejected | 401 | 401 / Pass | 401 / Pass |
| A06 | Correctly signed JWT without expiry is rejected | 401 | 200 / Fail | 401 / Pass |
| A07 | JWT outside Bearer scheme is rejected | 401 | 200 / Fail | 401 / Pass |
| A08 | String expiry claim is rejected | 401 | 200 / Fail | 401 / Pass |
| A09 | Manager cannot list all accounts | 403 | 403 / Pass | 403 / Pass |
| A10 | Manager cannot read another facility | 403 | 403 / Pass | 403 / Pass |
| A11 | Manager can read assigned facility | 200 | 200 / Pass | 200 / Pass |
| A12 | Super admin can review account list | 200 | 200 / Pass | 200 / Pass |
| I01 | Wrong ingest key is rejected without writes | 401 | 401 / Pass | 401 / Pass |
| I02 | String false must not be coerced to occupied; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I03 | Negative confidence is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I04 | Confidence above one is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I05 | Nonfinite confidence is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I06 | Duplicate slot update is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I07 | Unknown slot is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I08 | Camera from another facility is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I09 | Boolean facility ID is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I10 | Empty detection batch is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I11 | Invalid second entry causes no partial write; entire database unchanged | 422 | 500 / Fail | 422 / Pass |
| I12 | Object camera status is rejected safely; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I13 | Oversized batch is rejected; entire database unchanged | 422 | 200 / Fail | 422 / Pass |
| I14 | Non-object detection is rejected; entire database unchanged | 422 | 500 / Fail | 422 / Pass |
| I15 | Valid batch updates count to one occupied and one available | 200 | 200 / Pass | 200 / Pass |
| R01 | Simulated DB interruption returns 502 without writes | 502 | 502 / Pass | 502 / Pass |
| R02 | Next read succeeds after synthetic transport restored | 200 | 200 / Pass | 200 / Pass |
| E01 | Unexpected failure exposes only generic client error | 500 | 500 / Pass | 500 / Pass |

Timing observations (not an improvement claim):

- baseline: 14/30 security criteria; auth/me median 0.0676 ms across 100 local requests.
- hardened: 30/30 security criteria; auth/me median 0.074 ms across 100 local requests.
