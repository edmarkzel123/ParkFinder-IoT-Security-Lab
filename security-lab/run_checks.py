"""Offline, reproducible security evidence. Never contacts Appwrite or a camera."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import platform
import secrets
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "25835f2"
ENTRY = "appwrite/functions/parkfinder-api/src/main.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Lab:
    def __init__(self, api):
        self.api = api
        api.JWT_SECRET = secrets.token_urlsafe(48)
        api.AI_INGEST_API_KEY = secrets.token_urlsafe(48)
        api.APPWRITE_ENDPOINT = "https://example.invalid/v1"
        api.APPWRITE_PROJECT_ID = "offline-lab"
        api.APPWRITE_API_KEY = "offline-placeholder"
        api.PASSWORDS = api.CryptContext(schemes=["bcrypt"], bcrypt__rounds=4)
        self.password = secrets.token_urlsafe(16)
        self.db = {t: {} for t in api.TABLES}
        for n, role, facilities in [(1, "super_admin", []), (2, "facility_admin", [1]), (3, "facility_admin", [2])]:
            self.db["admins"][str(n)] = {"$id": str(n), "email": f"user{n}@example.invalid",
                "full_name": f"Synthetic User {n}", "role": role, "is_active": True,
                "approval_status": "approved", "facility_id": None, "facility_ids": json.dumps(facilities),
                "hashed_password": api.PASSWORDS.hash(self.password)}
        for n in (1, 2):
            self.db["facilities"][str(n)] = {"$id": str(n), "name": f"Lab Facility {n}", "total_slots": 2}
            self.db["cameras"][str(n)] = {"$id": str(n), "facility_id": n, "status": "offline"}
        for n in (1, 2):
            self.db["slots"][str(n)] = {"$id": str(n), "facility_id": 1, "slot_number": f"A{n}",
                "is_occupied": False, "confidence": 0.0}
        self.api._aw = self.transport
        self.fail_transport = False
        self.errors = []

    def transport(self, method, url, *, params=None, body=None):
        if self.fail_transport:
            raise self.api.ApiError(502, "Could not connect to Appwrite database")
        parts = url.split("/tables/")[1].split("/")
        table = next(k for k, v in self.api.TABLES.items() if v == parts[0])
        rows = self.db[table]
        if method == "GET" and len(parts) == 2:
            result, limit, offset = list(rows.values()), 100, 0
            for _, query in params or []:
                q = json.loads(query)
                if q["method"] == "equal":
                    result = [r for r in result if r.get(q["attribute"]) in q["values"]]
                elif q["method"] == "limit": limit = q["values"][0]
                elif q["method"] == "offset": offset = q["values"][0]
            return {"rows": copy.deepcopy(result[offset:offset + limit])}
        if method == "POST":
            rid = body["rowId"]
            rows[rid] = {"$id": rid, **body["data"]}
            return copy.deepcopy(rows[rid])
        rid = parts[2]
        if rid not in rows: raise self.api.ApiError(404, "Missing row")
        if method == "PATCH": rows[rid].update(body["data"])
        return copy.deepcopy(rows[rid])

    def token(self, user=2, **claims):
        return self.api.jwt.encode({"sub": str(user), "exp": int(time.time()) + 300, **claims},
                                   self.api.JWT_SECRET, algorithm="HS256")

    def call(self, method, path, body=None, headers=None):
        req = SimpleNamespace(method=method, path="/api/v1" + path, query={},
                              headers=headers or {}, body_json=body or {})
        res = SimpleNamespace(json=lambda body, status, headers: (body, status, headers))
        context = SimpleNamespace(req=req, res=res, error=self.errors.append)
        return self.api.main(context)

    def cases(self):
        results = []
        def run(identifier, control, objective, expected, action, invariant=None):
            start = time.perf_counter()
            response = action()
            elapsed = (time.perf_counter() - start) * 1000
            detail, actual, _ = response
            extra = invariant(detail) if invariant else True
            results.append(dict(id=identifier, control=control, objective=objective,
                                expected_status=expected, actual_status=actual,
                                additional_checks_passed=extra,
                                status="Pass" if actual == expected and extra else "Fail",
                                elapsed_ms=round(elapsed, 3)))
        auth = lambda token: {"authorization": "Bearer " + token}
        ingest_headers = {"x-api-key": self.api.AI_INGEST_API_KEY}
        detection = {"slot_number": "A1", "is_occupied": True, "confidence": 0.9}
        payload = {"facility_id": 1, "camera_id": 1, "slots": [detection]}
        run("A01", "authentication", "Valid synthetic login returns a usable exp-bearing JWT", 200,
            lambda: self.call("POST", "/auth/login", {"email": "user2@example.invalid", "password": self.password}),
            lambda b: self.call("GET", "/auth/me", headers=auth(b.get("access_token", "")))[1] == 200)
        run("A02", "authentication", "Wrong password is rejected", 401,
            lambda: self.call("POST", "/auth/login", {"email": "user2@example.invalid", "password": "incorrect"}))
        run("A03", "C1", "Missing JWT is rejected", 401, lambda: self.call("GET", "/auth/me"))
        forged = self.api.jwt.encode({"sub": "2", "exp": int(time.time()) + 300}, "incorrect-signature-key", algorithm="HS256")
        run("A04", "C1", "Forged JWT signature is rejected", 401,
            lambda: self.call("GET", "/auth/me", headers=auth(forged)))
        run("A05", "C1", "Expired JWT is rejected", 401,
            lambda: self.call("GET", "/auth/me", headers=auth(self.token(exp=int(time.time()) - 60))))
        no_exp = self.api.jwt.encode({"sub": "2"}, self.api.JWT_SECRET, algorithm="HS256")
        run("A06", "C1", "Correctly signed JWT without expiry is rejected", 401,
            lambda: self.call("GET", "/auth/me", headers=auth(no_exp)))
        run("A07", "C1", "JWT outside Bearer scheme is rejected", 401,
            lambda: self.call("GET", "/auth/me", headers={"authorization": self.token()}))
        run("A08", "C1", "String expiry claim is rejected", 401,
            lambda: self.call("GET", "/auth/me", headers=auth(self.token(exp=str(int(time.time()) + 300)))))
        run("A09", "authorization", "Manager cannot list all accounts", 403,
            lambda: self.call("GET", "/admin/users", headers=auth(self.token())))
        run("A10", "authorization", "Manager cannot read another facility", 403,
            lambda: self.call("GET", "/admin/facilities/2", headers=auth(self.token())))
        run("A11", "authorization", "Manager can read assigned facility", 200,
            lambda: self.call("GET", "/admin/facilities/1", headers=auth(self.token())))
        run("A12", "authorization", "Super admin can review account list", 200,
            lambda: self.call("GET", "/admin/users", headers=auth(self.token(1))),
            lambda b: all("hashed_password" not in row for row in b))
        run("I01", "ingest authentication", "Wrong ingest key is rejected without writes", 401,
            lambda: self.call("POST", "/ingest/slot-status", payload, {"x-api-key": "incorrect"}),
            lambda b: not self.db["records"])
        def malformed(body):
            before = copy.deepcopy(self.db)
            response = self.call("POST", "/ingest/slot-status", body, ingest_headers)
            self.unchanged = self.db == before
            self.db = before
            return response
        bad = [
            ("I02", "String false must not be coerced to occupied", {**payload, "slots": [{**detection, "is_occupied": "false"}]}),
            ("I03", "Negative confidence is rejected", {**payload, "slots": [{**detection, "confidence": -0.2}]}),
            ("I04", "Confidence above one is rejected", {**payload, "slots": [{**detection, "confidence": 1.2}]}),
            ("I05", "Nonfinite confidence is rejected", {**payload, "slots": [{**detection, "confidence": float("nan")}]}),
            ("I06", "Duplicate slot update is rejected", {**payload, "slots": [detection, detection]}),
            ("I07", "Unknown slot is rejected", {**payload, "slots": [{**detection, "slot_number": "UNKNOWN"}]}),
            ("I08", "Camera from another facility is rejected", {**payload, "camera_id": 2}),
            ("I09", "Boolean facility ID is rejected", {**payload, "facility_id": True}),
            ("I10", "Empty detection batch is rejected", {**payload, "slots": []}),
            ("I11", "Invalid second entry causes no partial write", {**payload, "slots": [detection, {"slot_number": "A2", "is_occupied": True, "confidence": "bad"}]}),
            ("I12", "Object camera status is rejected safely", {**payload, "camera_status": {}}),
            ("I13", "Oversized batch is rejected", {**payload, "slots": [detection] * 501}),
            ("I14", "Non-object detection is rejected", {**payload, "slots": [None]}),
        ]
        for ident, objective, body in bad:
            run(ident, "C2", objective + "; entire database unchanged", 422,
                lambda body=body: malformed(body), lambda b: self.unchanged)
        run("I15", "functionality", "Valid batch updates count to one occupied and one available", 200,
            lambda: self.call("POST", "/ingest/slot-status", payload, ingest_headers),
            lambda b: b.get("occupied_slots") == 1 and b.get("available_slots") == 1)
        before = copy.deepcopy(self.db)
        self.fail_transport = True
        run("R01", "recovery", "Simulated DB interruption returns 502 without writes", 502,
            lambda: self.call("GET", "/facilities"), lambda b: self.db == before)
        self.fail_transport = False
        run("R02", "recovery", "Next read succeeds after synthetic transport restored", 200,
            lambda: self.call("GET", "/facilities"))
        # This tests generic response suppression, not redaction of private platform logs.
        with patch.object(self.api, "_run", side_effect=RuntimeError("synthetic internal detail")):
            run("E01", "error handling", "Unexpected failure exposes only generic client error", 500,
                lambda: self.call("GET", "/health"), lambda b: b == {"detail": "Internal server error"})
        timings = []
        token = self.token()
        for _ in range(100):
            start = time.perf_counter()
            assert self.call("GET", "/auth/me", headers=auth(token))[1] == 200
            timings.append((time.perf_counter() - start) * 1000)
        return results, {"n": 100, "route": "GET /api/v1/auth/me", "median_ms": round(statistics.median(timings), 4),
                         "scope": "in-process JWT verification and fake DB; not network or YOLO latency"}


def main():
    # Remove external routing values before loading modules, even on a configured host.
    env = {"APPWRITE_ENDPOINT": "https://example.invalid/v1", "APPWRITE_API_KEY": "",
           "APPWRITE_PROJECT_ID": "offline-lab", "APPWRITE_FUNCTION_PROJECT_ID": "offline-lab",
           "JWT_SECRET_KEY": "", "AI_INGEST_API_KEY": ""}
    output = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "baseline_commit": BASELINE,
              "python": platform.python_version(), "platform": platform.system(),
              "dependencies": {name: version(name) for name in ["requests", "python-jose", "passlib", "bcrypt"]},
              "network": "Blocked: requests.request and socket.connect/connect_ex raise if called",
              "scope": "Route-level synthetic data with in-memory TablesDB; no live credentials"}
    with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, env), \
         patch("requests.request", side_effect=AssertionError("Network prohibited")), \
         patch("socket.socket.connect", side_effect=AssertionError("Network prohibited")), \
         patch("socket.socket.connect_ex", side_effect=AssertionError("Network prohibited")):
        baseline_file = Path(tmp) / "baseline.py"
        baseline_file.write_bytes(subprocess.check_output(["git", "show", BASELINE + ":" + ENTRY], cwd=ROOT))
        for label, path in [("baseline", baseline_file), ("hardened", ROOT / ENTRY)]:
            lab = Lab(load(path, "api_" + label))
            cases, benchmark = lab.cases()
            output[label] = {"tests": cases, "benchmark": benchmark,
                             "passed": sum(t["status"] == "Pass" for t in cases), "total": len(cases)}
    evidence = ROOT / "security-lab/evidence"
    evidence.mkdir(exist_ok=True)
    (evidence / "security-results.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    before = {t["id"]: t for t in output["baseline"]["tests"]}
    lines = ["# Reproducible security test results", "", "Generated: " + output["timestamp_utc"], "",
             "Local request entry point; synthetic in-memory database; outbound networking blocked.", "",
             "| ID | Objective | Expected HTTP | Baseline HTTP / result | Hardened HTTP / result |", "|---|---|---:|---|---|"]
    for t in output["hardened"]["tests"]:
        b = before[t["id"]]
        lines.append(f"| {t['id']} | {t['objective']} | {t['expected_status']} | {b['actual_status']} / {b['status']} | {t['actual_status']} / {t['status']} |")
    lines += ["", "Timing observations (not an improvement claim):", ""]
    for label in ("baseline", "hardened"):
        b = output[label]["benchmark"]
        lines.append(f"- {label}: {output[label]['passed']}/{output[label]['total']} security criteria; auth/me median {b['median_ms']} ms across {b['n']} local requests.")
    (evidence / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if output["hardened"]["passed"] != output["hardened"]["total"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
