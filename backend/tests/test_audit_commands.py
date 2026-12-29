"""CLI на одноразовых данных, в том числе при унаследованном адресе иной БД."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from .integrity_fixtures import (
    BASE,
    BOOKING,
    crm_fixture,
    make_material_booking,
    post,
    sqlite_template_fixture,
)

__all__ = ["crm_fixture", "sqlite_template_fixture"]

SCRIPTS = Path(__file__).resolve().parents[2] / "audit/scripts"


def invoke(script, *args, url=None, other=None, expected=0):
    env = dict(os.environ, PYTHONUTF8="1", PYTHON_DOTENV_DISABLED="1")
    env.pop("CRM_AUDIT_SNAPSHOT_URL", None)
    if other:
        env.update(BACKEND_DATABASE_URL=other, POSTGRES_URL=other, DATABASE_URL=other)
    if url:
        env["CRM_AUDIT_SNAPSHOT_URL" if script == "prod_baseline" else "DATABASE_URL"] = url
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / f"{script}.py"), *args],
        cwd=SCRIPTS, capture_output=True, encoding="utf-8", timeout=60, env=env, check=False,
    )
    assert result.returncode == expected, (result.stdout[-300:], result.stderr[-700:])
    return result.stdout


def test_idempotency_never_replaces_any_database_or_applies_to_inherited_url(tmp_path):
    unused = tmp_path / "other.sqlite3"
    other = f"sqlite:///{unused.as_posix()}"
    scratch = tmp_path / "scratch.sqlite3"
    url = f"sqlite:///{scratch.as_posix()}"
    invoke("migration_idempotency", "--check", other=other)
    invoke("migration_idempotency", "--prepare", url=url, other=other)
    before = scratch.read_bytes()
    assert before.startswith(b"SQLite format 3")
    invoke("migration_idempotency", "--prepare", url=url, other=other, expected=1)
    invoke("migration_idempotency", "--indexes", url=url, other=other)
    assert scratch.read_bytes() == before
    assert not unused.exists()


def test_baseline_requires_snapshot_and_never_creates_database(tmp_path):
    missing = tmp_path / "missing.sqlite3"
    url = f"sqlite:///{missing.as_posix()}"
    invoke("prod_baseline", "--check-copy", other=url, expected=2)
    invoke("prod_baseline", "--check-copy", url=url, expected=2)
    invoke("prod_baseline", "--db", url, expected=2)
    assert not missing.exists()


def test_read_only_baseline_detects_changed_client_and_payout_basis(crm, tmp_path):
    post(crm, BASE + "/topup", {"clientId": "one", "amount": 800})
    post(crm, "/api/owner/deposits/two/topup", {"clientId": "two", "amount": 800})
    bid, _ = make_material_booking(crm)
    assert crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True}).status_code == 200
    share = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()["ownerShares"][0]
    payment = post(crm, "/api/owner/owners/pay-salary", {
        "ownerId": share["ownerId"], "amount": "100.50", "clientRequestId": "copy-basis",
    })
    m = crm.m
    with crm.db.begin() as db:
        db.add(m.UploadedFile(id="image", filename="photo.jpg", mime_type="image/jpeg", data=b"test-image"))
        db.get(m.Client, "one").telegram_id = "9753197531"
        db.add(m.AppSetting(key="qa.private", value={"secret": "private-setting-1"}))
    crm.engine.dispose()
    original = crm.path.read_bytes()
    url = f"sqlite:///{crm.path.as_posix()}"
    report = tmp_path / "before.json"
    invoke("prod_baseline", "--check-copy", "--db", url, url=url, expected=2)
    invoke("prod_baseline", "--check-copy", "--out", report, url=url)
    text = report.read_text(encoding="utf-8")
    initial = json.loads(text)
    assert BOOKING["clientPhone"] not in text and "test-image" not in text and "photo.jpg" not in text
    assert "private-setting-1" not in text and "9753197531" not in text
    assert len(initial["counts"]) == len(m.Base.metadata.tables)
    assert set(initial["fingerprints"]) == set(initial["counts"]) - {"schema_migrations"}
    assert not any(initial["checks"].values()) and initial["uploaded_files_bytes"] == 10
    assert json.loads(invoke("prod_baseline", "--compare", report, url=url))["differences"] == []
    invoke("prod_baseline", "--check-copy", "--out", report, url=url, expected=2)
    assert crm.path.read_bytes() == original and report.read_text(encoding="utf-8") == text
    with crm.db.begin() as db:
        # Балансы и сумма журнала неизменны, операция попала в другой профиль.
        for txn in db.query(m.DepositTransaction):
            txn.client_id = "two" if txn.client_id == "one" else "one"
        db.get(m.UploadedFile, "image").data = b"new--image"
        db.get(m.Client, "one").telegram_id = "9753197532"
        db.get(m.AppSetting, "qa.private").value = {"secret": "private-setting-2"}
        db.get(m.PayrollEntry, payment["payoutId"]).amount += 1
    changed = json.loads(invoke("prod_baseline", "--compare", report, url=url, expected=1))
    assert changed["checks"]["payout_basis"] == changed["checks"]["owner_expense"] == 1
    assert "fingerprints.deposit_transactions" in changed["differences"]
    assert "fingerprints.uploaded_files" in changed["differences"]
    assert {"fingerprints.clients", "fingerprints.app_settings"} <= set(changed["differences"])
    assert "private-setting-" not in json.dumps(changed) and "9753197532" not in json.dumps(changed)


def test_sqlite_snapshot_includes_committed_wal_and_preserves_source(crm, tmp_path):
    import hashlib
    import sqlite3
    from contextlib import closing

    crm.engine.dispose()
    backup = tmp_path / "резерв с пробелами.sqlite3"
    other = tmp_path / "other.sqlite3"
    with closing(sqlite3.connect(crm.path)) as writer:
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("UPDATE clients SET car = 'Копия' WHERE id = 'one'")
        writer.commit()
        assert Path(f"{crm.path}-wal").stat().st_size
        before = crm.path.read_bytes()
        writer.execute("UPDATE clients SET car = 'Не зафиксировано' WHERE id = 'one'")
        args = ["--source", crm.path, "--out", backup]
        report = invoke("backup_sqlite", *args, other=f"sqlite:///{other.as_posix()}")
        assert not other.exists()
        assert report.strip() == "SHA256 " + hashlib.sha256(backup.read_bytes()).hexdigest()
        assert crm.path.read_bytes() == before
        with closing(sqlite3.connect(backup.as_uri() + "?mode=ro", uri=True)) as restored:
            assert restored.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert restored.execute("PRAGMA foreign_key_check").fetchall() == []
            assert restored.execute("SELECT car FROM clients WHERE id = 'one'").fetchone() == ("Копия",)
        writer.rollback()
    assert not Path(f"{backup}-wal").exists()
    assert not Path(f"{backup}-shm").exists()
    invoke("backup_sqlite", *args, expected=2)
    assert report.strip() == "SHA256 " + hashlib.sha256(backup.read_bytes()).hexdigest()


def test_sqlite_snapshot_rejects_bad_source_same_path_and_stale_journal(crm, tmp_path):
    crm.engine.dispose()
    source = crm.path.read_bytes()
    target = tmp_path / "copy.db"
    bad = tmp_path / "bad.db"
    invoke("backup_sqlite", "--source", bad, "--out", target, expected=2)
    assert not bad.exists() and not target.exists()
    bad.write_bytes(b"not a database")
    invoke("backup_sqlite", "--source", bad, "--out", target, expected=2)
    assert not target.exists()
    invoke("backup_sqlite", "--source", crm.path, "--out", crm.path, expected=2)
    for suffix in ("-wal", "-shm", "-journal"):
        dest = tmp_path / f"copy{suffix}.db"
        journal = Path(f"{dest}{suffix}")
        journal.write_bytes(b"untouched")
        invoke("backup_sqlite", "--source", crm.path, "--out", dest, expected=2)
        assert not dest.exists() and journal.read_bytes() == b"untouched"
    assert crm.path.read_bytes() == source


def test_api_check_handles_nested_types_async_routes_and_single_json_body(tmp_path):
    import shutil

    app = tmp_path / "backend/app"
    ui = tmp_path / "frontend/src"
    scripts = tmp_path / "audit/scripts"
    for folder in (app, ui, scripts):
        folder.mkdir(parents=True)
    for name in ("route_matrix.py", "check_api_drift.py"):
        shutil.copyfile(SCRIPTS / name, scripts / name)
    (app / "main.py").write_text(
        "raise RuntimeError('Static check must not import app')\n"
        "@app.post(\n    '/api/contact',\n)\n"
        "async def contact(): _require_client_phone_verification()\n"
        "@router.get(path='/api/cards/{card_id}')\n"
        "def card(ctx=Depends(_bootstrap_session)): pass\n"
        "@app.post(settings.telegram_webhook_path)\n"
        "async def inbound(): secure_equals(header, telegram_webhook_secret())\n",
        encoding="utf-8",
    )
    source = (
        "apiRequest<Array<Omit<Card, 'phone'> & {\n"
        "id: string;\nname: string;\ncar: string;\nplate: string;\n"
        "}>>('/api/contact', {headers: {a: 'a', b: 'b'}, body: fields, method: 'POST'});\n"
        "useFinanceQuery<Card>(open ? `/api/cards/${id}?year=2026` : null);\n"
        "fetch(base + '/api/contact', { method: 'POST', body: JSON.stringify(fields) });\n"
        "const check = path === '/api/extra';"
    )

    def check(code, name="check_api_drift"):
        (ui / "test.ts").write_text(code, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(scripts / (name + ".py"))], cwd=tmp_path, check=False,
            env=dict(os.environ, PYTHONUTF8="1"), capture_output=True, encoding="utf-8", timeout=10,
        )

    assert check(source, "route_matrix").returncode == 0
    matrix = (tmp_path / "audit/reports/route_matrix.md").read_text(encoding="utf-8")
    assert "/api/contact` | contact" in matrix and "settings.telegram_webhook_path" in matrix
    assert "contact | OPEN?" in matrix
    assert "card | session+" in matrix
    assert "inbound | Telegram webhook secret" in matrix
    valid = check(source)
    assert valid.returncode == 0 and "calls=2 routes=3" in valid.stdout and "dynamic=0" in valid.stdout
    assert "method_mismatch=1" in check(source.replace("'POST'", "'DELETE'", 1)).stdout
    assert "broken=1" in check(source.replace("/api/cards/", "/api/typo/")).stdout
    double = check(source.replace("body: fields", "body: JSON.stringify(fields)"))
    assert double.returncode != 0 and "Двойное кодирование" in double.stderr
