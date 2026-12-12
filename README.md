# ParkFinder IoT Security Lab

Independent **activity-only** copy of [bKuroko/ParkFinder2](https://github.com/bKuroko/ParkFinder2), source commit `5f1dc96`.
Original authors retain credit. No license grant is implied. This is not a deployment or a fork connected to production.

## Start here

- [Activity report](security-lab/LAB_REPORT.md)
- [Pre-implementation scope and risk plan](security-lab/PLAN.md)
- [Before/after test matrix](security-lab/evidence/RESULTS.md)
- [Machine-readable evidence](security-lab/evidence/security-results.json)
- [Architecture and trust boundaries](security-lab/ARCHITECTURE.md)
- [Original project instructions](docs/UPSTREAM_README.md) (historical context, not lab launch instructions)

## Reproduce locally (PowerShell)

```powershell
py -m venv .venv
./.venv/Scripts/python.exe -m pip install -r appwrite/functions/parkfinder-api/requirements.txt
./.venv/Scripts/python.exe security-lab/run_checks.py
./.venv/Scripts/python.exe -m unittest discover -s appwrite/tests -v
```

The runner blocks outbound requests and uses generated ephemeral credentials and synthetic in-memory records.
It does not start a local HTTP server, connect to Appwrite, or process real camera footage.
No production environment files are needed. Fake bcrypt uses four rounds for test speed only; application settings are unchanged.

## Controls implemented only in this copy

1. Require correctly signed Bearer JWTs with valid subject and finite future expiry.
2. Validate complete occupancy batches and camera/facility ownership before writes.

Supporting changes sanitize copied examples, remove Appwrite/EAS deployment binding, and point the copied mobile preview configuration at localhost.
The PostgreSQL backend is retained as upstream context and is **not** hardened by these changes.
The inherited dependency versions are recorded, not certified current or vulnerability-free.

## Separation and rollback

Original checkout: `C:/Users/Lenovo/ParkFinder2` (untouched).
Activity checkout: `C:/Users/Lenovo/ParkFinder-IoT-Security-Lab`.
Sanitized baseline commit: `25835f2`. Review changes with `git diff 25835f2 -- appwrite/`.
For an isolated rollback rehearsal, create another local clone and check out `25835f2`; do not deploy it.
Do not add an upstream push remote or deploy to the capstone Appwrite project.
Ignore copied output/tmp/build files; do not upload their contents separately.

## Before class submission

- Confirm course/section/group/adviser details and each member's actual contribution.
- Review the report and obtain any required test authorization/instructor verification.
- Capture your own demonstration screenshots; logs here are actual automated runs, not evidence of member participation.
- Run remaining TLS, physical device, and genuine restore tests only in a separately authorized lab if required.
- Rotate/revoke the upstream server key if the group confirms it remains active. Sanitizing this copy does not revoke earlier exposure.
