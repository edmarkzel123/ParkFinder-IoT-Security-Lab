# Architecture, data flows, and trust boundaries

Figure 1. ParkFinder reference architecture and laboratory boundary (2026-12-12).
Diagram derived from the supplied capstone architecture and the copied source.
Solid arrows describe the system; the separate harness replaces cloud storage
during the activity. No camera or live cloud participates in the recorded tests.

```mermaid
flowchart LR
  subgraph Site[Physical site boundary - reference only]
    Camera[Camera / video input] -->|video locally; exact device protocol needs verification| YOLO[Laptop: YOLOv8 / OpenCV]
  end
  subgraph Clients[Untrusted client / network boundary]
    Mobile[Motorist Android app: public reads]
    Manager[Parking manager browser: assigned facilities]
    Super[Super administrator browser: privileged reviews]
  end
  YOLO -->|HTTPS JSON occupancy + X-API-Key| API[Appwrite Function API: C1 JWT checks / C2 ingest validation]
  Mobile -->|HTTPS public GET| API
  Manager -->|HTTPS Bearer JWT| API
  Super -->|HTTPS Bearer JWT| API
  subgraph Cloud[Cloud service boundary - reference only]
    API -->|HTTPS TablesDB API / server key| DB[Appwrite TablesDB]
  end
```

```mermaid
flowchart LR
  Tests[Synthetic test cases] -->|in-process requests; no TLS claimed| Entry[Copied API main context]
  Entry --> Controls[C1 JWT validation / C2 batch preflight]
  Controls --> Fake[In-memory TablesDB transport]
  Entry --> Evidence[HTTP status + invariant checks + JSON / Markdown evidence]
  Guard[Network guard] -. blocks .-> Network[External cloud / network]
```

## Assets, access and attack surfaces

| Asset/component | Data/function | Boundary/exposure | Concern | Authorized responsibility |
|---|---|---|---|---|
| Camera and video | Raw parking-area imagery | Physical access and camera/laptop connection | Tampering, privacy, obstruction | Authorized site staff and detector operator |
| Detector laptop | Slot classification and ingest credential | Local process to API | Stolen shared key, malformed/forged occupancy | Detector operator; ingest updates only |
| API authentication | Password hash, signed token, account identity | Public login to protected API | Password attacks, missing-expiry JWT | Approved manager/super admin |
| API ingest | Facility ID, camera ID, slot Boolean/confidence | Untrusted JSON crossing backend boundary | Type coercion, cross-facility camera mutation | Authorized ingest service |
| Facilities and occupancy | Public availability and private history | API to database | Integrity loss, unauthorized changes | Public read subset; assigned manager changes; super admin reviews |
| Administrative accounts | Names, emails, password hashes and permissions | Protected administrative endpoint | Disclosure or unauthorized deletion | Super admin account administration; own manager profile |
| Cloud key and JWT secret | Server-side signing and database access | Function environment / repository | Example-file exposure or excessive scopes | Server operator only, never mobile users |
| Logs, backups, source | Evidence and recovery information | Git, local files and cloud console | Secret leakage, tampering, missing recovery | Team/instructor with approved access |

Public motorists are not account records. Role permissions are enforced by the
server, with existing facility_ids assignments. The shared ingest key is still
not a per-device/per-facility identity; C2 camera checks do not solve key theft.
