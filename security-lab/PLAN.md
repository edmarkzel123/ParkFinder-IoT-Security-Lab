# ParkFinder IoT security laboratory plan

This repository is an independent, sanitized snapshot of bKuroko/ParkFinder2 at
5f1dc96. The original capstone checkout and deployed Appwrite project are excluded
from all mutations and tests. No production credentials or historical commits are
imported. The team owns the academic activity; upstream contributors retain credit
for the original application. No new license is asserted over their work.

## Boundary and method (written before implementation)

Assess only the copied Python Appwrite Function API. Execute route-level requests
through its real request entry point with a synthetic, in-memory TablesDB transport.
Block outbound network access in the runner. Use generated disposable credentials.
Do not deploy, ingest real camera data, contact the hotel network, or change cloud
schema, accounts, or rows. Device hardening, on-wire TLS, and real backup/restore
require later authorized environment tests; do not mark them Pass here.

## Risk ranking

Likelihood and impact use 1-5; score = L x I. Bands: 1-4 Low, 5-9 Moderate,
10-16 High, 17-25 Critical. These are provisional classroom judgments.

| Priority | Scenario and existing safeguard | L | I | Score | Treatment |
|---|---|---:|---:|---:|---|
| 1 | A tracked example contains a server-key-shaped value; exposure may grant database access if active. Git ignores actual .env files, but not examples. | 4 | 5 | 20 | Sanitize copy, start new history; group must rotate upstream key if active. |
| 2 | Malformed occupancy data such as string "false" is coerced to true; an authorized faulty or compromised sender can corrupt counts. Existing shared ingest key does not validate payloads. | 3 | 4 | 12 | C2 validate the complete batch and camera/facility relation before writes. |
| 3 | A correctly signed token without exp remains acceptable. Existing signature and role checks help, but do not require expiry. | 3 | 4 | 12 | C1 require valid Bearer JWT with finite future exp and numeric subject. |

## Selected changes

- C1: enforce token expiry and shape on the server, retaining existing role and
  facility authorization. Real login already issues exp-bearing tokens.
- C2: validate ingest types, bounds, slot uniqueness, known slots, and camera
  ownership; reject invalid batches before any state changes. Compare ingest keys
  using constant-time comparison.
- C3 supporting hygiene: remove copied deployment binding and live API defaults;
  exclude credentials/builds; scan staged content before push.

## Expected verification

Test valid/invalid login, missing/forged/expired/expiry-less tokens, cross-facility
and privileged requests, malformed occupancy batches and foreign cameras, valid
occupancy updates, unchanged state on rejection, generic failure behavior, and
recovery after a simulated database transport failure. Record expected and actual
HTTP status, timings, evidence and limitations. Compare identical cases before
and after controls. Run existing lot-management regression tests with exp-bearing
test JWTs. See report for exact steps and results; no user study is implied.

## Human-owned completion

Confirm group number, course/section, member assignments and actual contributions;
conduct any required device/TLS/restore tests in a separately authorized lab;
review and sign the report. Instructor verification remains unfilled.
