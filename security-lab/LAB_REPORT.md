# ParkFinder IoT Security Laboratory Activity

Report date: December 12, 2026. Status: implemented local controls and recorded tests;
group metadata, individual contributions and instructor verification remain pending.

## 1. Activity purpose and evidence basis

The supplied BSIT activity requires project-specific architecture and risk analysis,
implementation, controlled verification, limitations, and individual accountability.
Although its overview says at least one control, Activity 3, the rubric and acceptance
checklist require at least two. This activity implements two controls in a separate
copy of ParkFinder. It does not alter the original capstone code or deployed backend.

Source documents reviewed: ParkFinder Capstone project (21).pdf and
BSIT_IoT_Security_Capstone_Laboratory_Activity-1.docx supplied by the user.
The reference deployment processes camera video locally and distributes derived
occupancy through Appwrite to Android motorists and web administrators. The
capstone pilot's 14 slots are context only. The security tests use two synthetic
slots and two facilities; these tests are not a repeat of the physical pilot.

## 2. Project profile and scope

| Field | Response |
|---|---|
| Project | ParkFinder: An Android-Based Tool for Finding Available Parking Spaces Using YOLO Technology |
| Need / users | Help motorists check parking availability; managers review assigned facilities; super admin reviews facilities and accounts |
| Type / stage | Hybrid camera-based monitoring, web, mobile and database; working prototype |
| Reference devices | Camera, laptop, Android phone and browser device |
| Applications | YOLOv8/OpenCV detector; Expo/React Native mobile; React/Vite web; Python Appwrite Function |
| Protocols | Reference cloud links use HTTPS JSON REST; exact camera connection requires device verification |
| Storage | Reference: Appwrite TablesDB. This run: in-memory synthetic TablesDB substitute |
| Important data | Occupancy integrity, account identities/password hashes, JWTs, ingest/server keys and logs |
| External services | Appwrite Cloud; Expo build service; map provider; GitHub. None used for security traffic tests |
| In scope | Copied Appwrite API authentication, authorization regression, ingest validation and synthetic recovery |
| Excluded | Live Appwrite, hotel network, actual camera, hosted functions, mobile/web runtime, PostgreSQL backend, raw footage and real personal data |
| Authorization | User authorized a separate activity repository and activity-only changes; no inference of permission to attack a deployed system |
| Tool versions | Python and four API dependency versions in evidence/security-results.json; full installed inventory in requirements-tested.txt |
| Group metadata | Course, section, group number, members' contributions and adviser: team to confirm |

The independent repository is a sanitized fresh snapshot of bKuroko/ParkFinder2,
commit 5f1dc96. It does not import upstream history. No actual .env, server key,
deployment binding or generated build is intentionally committed. See PLAN.md for
the scope established before implementation and ARCHITECTURE.md for Figure 1,
data-flow directions, boundaries, access roles and asset inventory.

## 3. Prioritized threats and risk treatment

Likelihood and impact use the activity's 1-5 ratings. Risk equals L x I. Scores
1-4 are Low, 5-9 Moderate, 10-16 High, and 17-25 Critical. Ratings are classroom
judgments about plausible consequences, not observed attack frequencies.

| Priority | Scenario / weakness | L | I | Score | Rationale and treatment |
|---|---|---:|---:|---:|---|
| 1 | Server-key-shaped value in tracked example | 4 | 5 | 20 Critical | Tracked examples are easy to copy; an active server key could expose or modify cloud rows. Sanitized in new history; original owner must rotate if active. Key validity was not tested. |
| 2 | Trusted-key caller sends malformed occupancy | 3 | 4 | 12 High | A faulty/compromised detector could publish incorrect counts. Existing key authenticates a sender, not data quality. Implement C2 preflight. |
| 3 | Signed token lacks expiry and is accepted | 3 | 4 | 12 High | A misissued signed token can persist. Signature checks already exist but exp was optional. Implement C1 and retain backend role checks. |

Residual risk: stolen signing or ingest keys remain dangerous; exp validation does
not replace revocation, and payload validation cannot identify plausible false data.

## 4. Control selection and implementation

| Area | Selected treatment / applicability | Implementation and evidence |
|---|---|---|
| Identity/authentication | C1: exact Bearer scheme, verified HS256 signature, required numeric-account subject and finite future numeric expiry | Copied main.py _current_admin; A03-A08 |
| Authorization | Retain existing role/facility checks; verify on backend | A09-A12 and four lot regression tests |
| Application/API integrity | C2: positive integer IDs; nonempty batch of at most 500; Boolean occupancy; finite confidence in [0,1]; known unique slots; matching camera facility | Copied main.py _validate_ingest and ingest route; I02-I15 |
| Credential handling | Sanitized examples; server/client deployment binding removed; ephemeral credentials; constant-time ingest-key comparison | .env.example, appwrite.config.json, mobile config; staged/history scan |
| Secure communication | Reference HTTPS preserved; no certificate bypass added | Configuration context only; T03 Not Tested |
| Data/privacy | Synthetic users only; no real video, passwords or active keys in evidence | In-memory fixtures and generated keys |
| Logging | Generic client error response preserved; private exception logs are not proven redacted | E01; real log review Not Tested |
| Availability/recovery | Existing generic errors; synthetic transport interruption and next-request recovery | R01-R02; not a real network interruption |
| Backup/restore | Git baseline retained; rollback instructions documented | Real cloud data backup/restore Not Tested |
| Device/firmware | No physical device in harness | T08 Not Tested; needs separate authorized device inspection |

Preflight validates all detections before the first write. This prevents the tested
partial-write condition caused by malformed later entries. It does NOT provide
database transactions: a backend failure during an otherwise valid batch may still
leave partial writes. Replay protection and per-device ingest identities are absent.

### Implementation log

All entries below are agent-assisted changes dated December 12, 2026. They are not
claims that a named student personally completed a task.

| Step | Location | Evidence |
|---|---|---|
| Created sanitized independent baseline and risk plan | Git root / PLAN.md | baseline 25835f2; original source 5f1dc96 |
| Required signed JWT expiry, subject and Bearer scheme | appwrite/functions/parkfinder-api/src/main.py | diff from baseline; A06-A08 retest |
| Added complete ingest validation and camera ownership check | same file | I02-I14 retest |
| Updated regression test token fixture to contain expiry | appwrite/tests/test_lot_management.py | regression-tests.txt |
| Added blocked-network before/after runner | security-lab/run_checks.py | security-results.json / RESULTS.md |
| Removed activity copy's EAS/Appwrite project binding | mobile/app.json, mobile/eas.json, appwrite.config.json | Git diff; no new deployment |

## 5. Reproducible test method

Install the inherited Appwrite API dependencies in the activity .venv, then run
`python security-lab/run_checks.py` using that environment. The runner loads the
sanitized baseline API from Git commit 25835f2 and the changed API from disk. For
each, it generates disposable keys and a password, seeds identical synthetic users,
facilities, camera records and slots, and calls the actual API main(context).
Only its database transport is replaced. Outbound requests and socket connection
APIs are blocked. No HTTP server, browser or physical camera participates.

Exact routes, bodies and headers for every case are in run_checks.py. The common
valid ingest body is facility_id 1, camera_id 1, slots [{slot_number: A1,
is_occupied: true, confidence: 0.9}]. Cases I02-I14 each replace the indicated field
or batch. For each rejected payload, the complete in-memory database is compared
with its pre-request copy, including records/logs/snapshots. Expected HTTP values,
actual HTTP values, invariant outcomes, timestamps and timings are saved in JSON.
The runner returns a failing exit code if any hardened criterion fails.

Authentication uses a valid synthetic user, incorrect password, missing token,
wrong signature, expired token, correctly signed token without expiry, missing
Bearer prefix, and a string expiry. Authorization checks protected routes using
an approved facility manager and a super administrator. No real accounts are used.

For recovery, the fake transport raises a 502 error before any database operation,
then is restored and the next read is required to succeed. E01 injects a synthetic
unexpected exception and checks that the HTTP response contains only a generic
message. This is not a private-log redaction test.

### Required template test categories

| Template category | Actual scope and evidence | Status |
|---|---|---|
| T01 Authentication | A01-A08: real password/JWT code with synthetic identities | Pass in local harness |
| T02 Authorization | A09-A12 plus regression tests: role and facility restrictions | Pass in local harness |
| T03 Transport | No live HTTPS handshake or packet capture performed | Not Tested |
| T04 Input handling | I02-I14: malformed batches rejected without state changes | Pass in local harness |
| T05 Data protection | Sanitized new Git history and client output field check; no live database/log/backup audit | Partial |
| T06 Recovery | R01-R02 synthetic database interruption/recovery only; no real network disruption | Partial |
| T07 Backup/restore | Git rollback procedure documented; real database restore not executed | Not Tested |
| T08 Device hardening | No camera/laptop ports or firmware inspected | Not Tested |

The complete case-by-case before/after matrix is evidence/RESULTS.md. A baseline
failure means a selected acceptance criterion was not met, not that an exploit
against the production deployment has been demonstrated.

## 6. Results, retests and evaluation

The first recorded run demonstrated 14/30 criteria on the sanitized baseline and
30/30 on the changed API. All four inherited lot-management regression tests passed
after their synthetic JWT fixture was updated to include expiry. These are bounded
local results, not a claim that the system is fully secure.

| Failed baseline cases | Root cause | Remediation | Recorded retest |
|---|---|---|---|
| A06-A08 | Optional exp; permissive scheme; numeric-string expiry accepted | C1 explicit token shape and claim checks | All three meet criterion in hardened run |
| I02-I10, I12-I13 | Coercion, missing bounds/uniqueness and camera ownership checks | C2 whole-batch validation | All meet criterion in hardened run |
| I11 | Valid first detection written before invalid second entry fails | Preflight every detection before processing | 422 with entire fake database unchanged |
| I14 | Non-object detection raises unexpected exception | Explicit detection object check | 422 with entire fake database unchanged |

Evidence timestamps record actual retest date/time. Baseline HTTP results and
additional invariant outcomes are preserved in JSON; they are not overwritten
with successful retest values.

The valid ingest operation returned one occupied and one available slot in both
versions. Valid login and assigned-facility access remained functional. In the first
run, median auth/me processing was 0.0676 ms before and 0.0740 ms after, across 100
in-process requests per version. This is one local sample, excluding HTTP/TLS,
cloud delay, detection and browser rendering. It supports no general performance
improvement claim. Each rerun records its own timings in JSON.

Stricter validation trades compatibility for explicit failure: payloads with string
Booleans, missing confidence, empty batches or unknown slots now receive 422 instead
of being silently accepted/skipped. Legacy signed JWTs without exp are rejected;
normal login already emits expiry. No end-user usability study was performed for
these security changes. No SUS score is inferred from automated tests.

## 7. Guide-question responses

1. Exposed components: ingest endpoint, public login, protected administration,
   cloud credentials, detector laptop/camera connection and third-party dependencies.
   The test boundary covers the copied API only.
2. Top risks: tracked server-key exposure (20), malformed telemetry (12), and
   expiry-less signed tokens (12). See Section 3 for project-specific rationale.
3. C1 addresses indefinite/malformed token acceptance; C2 protects telemetry type,
   range and facility integrity. Sanitization supports credential hygiene.
4. Authentication is enforced in the API, using password verification and JWT
   verification; A01-A08 provide repeatable acceptance/rejection evidence.
5. Server-side role/facility restrictions are verified by A09-A12 and regression
   tests, not by observing hidden buttons.
6. Reference credential-bearing links use HTTPS. Local tests do not verify TLS;
   packet/handshake evidence still needs an authorized environment.
7. Keys belong in function environment variables and must never be copied into
   clients. This harness generates ephemeral keys. The group must rotate the
   exposed upstream key if active; no rotation was performed here.
8. Git diffs/examples show configuration. JSON assertions and regression output
   show executed tests. Neither proves a production rollout.
9. Sixteen baseline criteria failed; changes and same-input retests are recorded
   above. Template categories with incomplete coverage remain Partial/Not Tested.
10. One 100-request local benchmark per version records overhead; no network or
    field reliability, user task completion, or SUS measurements were collected.
11. Remaining risks include shared ingest-key compromise, replay, transactions,
    rate limiting, dependency vulnerabilities, CORS, private log exposure and
    physical camera compromise. Broader claims need additional tests.
12. Maintenance should include key rotation, access review, dependency review,
    protected security logs, alert handling, camera inspection and real restore
    drills in a dedicated environment.

## 8. Individual accountability and group reflection

| Member | Proposed responsibility (team must confirm) | Evidence to add | Completed? |
|---|---|---|---|
| Team member 1 | Architecture and asset/risk inventory | Own reviewed diagram and rationale | Not recorded |
| Team member 2 | JWT control review and demonstration | Own commit/screenshot and explanation | Not recorded |
| Team member 3 | Ingest validation review and demonstration | Own commit/screenshot and explanation | Not recorded |
| Team member 4 | Reproduce tests, analyze results and assemble report | Own run, analysis and reflection | Not recorded |

Agent-generated implementation is disclosed. Individual participation, initials,
group reflection, course/section/group/adviser and instructor signature must be
completed by the real participants. Suggested reflection prompt: how did the
malformed second detection demonstrate why authentication alone is insufficient?

## 9. Conclusion and submission checklist

The isolated activity demonstrated two server-side security controls: mandatory
JWT expiry/shape checks and ingest batch validation before writes. Thirty defined
local criteria and four existing regression tests passed. Results demonstrate
the tested rejection and preservation behaviors using synthetic data. Physical
device security, live transport protection, genuine data restore and production
deployment remain outside the demonstrated scope.

- Architecture, inventory and prioritized risk record: included.
- Two implemented controls and reproducible before/after evidence: included.
- Report PDF and source/repository link: provide with submission.
- Own screenshots dated/captioned: capture during team demonstration, if required.
- Group metadata and actual individual contribution statements: pending.
- TLS/device/restore tests or instructor-approved scope exceptions: pending.
- Instructor verification: not completed by the agent.
