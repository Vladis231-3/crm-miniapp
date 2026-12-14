"""Контракт ленты и массовой отметки уведомлений на SQLite в памяти."""
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session


@pytest.fixture
def inbox(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main
    from app.database import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    try:
        with Session(engine, expire_on_commit=False) as db:
            yield main, db
    finally:
        engine.dispose()


@pytest.mark.parametrize("role", ["client", "worker", "owner", "admin", "accountant"])
def test_notification_scope_in_session_poll_and_mark_all(inbox, role):
    app, db = inbox
    session = {"actorId": "me", "role": role, "displayName": "Me"}
    if role == "client":
        db.add(app.Client(id="me", name="Me", phone="123"))
    else:
        db.add(app.StaffUser(id="me", role=role, login="me", name="Me", password_hash="test"))
    other_role = {"admin": "accountant", "accountant": "admin"}.get(role, "admin")
    start = datetime(2026, 1, 1, tzinfo=UTC)
    for i, (name, target_role, recipient) in enumerate([
        ("personal", role, "me"), ("shared", role, None), ("other", role, "other"),
        ("hidden", role, "me"), ("read", role, "me"),
        ("peer", other_role, "me"), ("peer-shared", other_role, None), ("unrelated", other_role, "other"),
    ]):
        db.add(app.Notification(
            id=name, recipient_role=target_role, recipient_id=recipient, message=name,
            created_at=start + timedelta(minutes=i), deleted_at=start if name == "hidden" else None,
            read=name == "read",
        ))
    db.commit()
    expected = ["read", "personal"]
    if role in {"admin", "accountant", "owner"}:
        expected.insert(1, "shared")
    if role in {"admin", "accountant"}:
        expected = ["peer-shared", "peer", *expected]
    polled = app.list_my_notifications(session, db)
    assert [item.id for item in polled] == expected
    assert app._build_bootstrap(db, session, compact=True).notifications == polled
    app.mark_all_notifications_read(app.ReadAllNotificationsRequest(role=role), session, db)
    marked = set(db.scalars(select(app.Notification.id).where(app.Notification.read.is_(True))))
    assert marked == {"personal", "hidden", "read"} | ({"shared"} if "shared" in expected else set())


def test_poll_and_read_all_do_not_materialize_notification_entities(inbox):
    app, db = inbox
    session = {"actorId": "me", "role": "worker"}
    db.add_all(app.Notification(
        id=f"n-{i}", recipient_id="me", recipient_role="worker", message=f"message {i}",
    ) for i in range(1100))
    db.commit()
    statements = []

    @event.listens_for(db.get_bind(), "before_cursor_execute")
    def capture(conn, cursor, statement, params, context, many):
        statements.append((statement.split()[0], many))

    @event.listens_for(db, "loaded_as_persistent")
    def check_projection(session, instance):
        assert not isinstance(instance, app.Notification)

    assert len(app.list_my_notifications(session, db)) == 1100
    app.mark_all_notifications_read(app.ReadAllNotificationsRequest(role="worker"), session, db)
    assert statements == [("SELECT", False), ("UPDATE", False)]
    assert all(item.read for item in app.list_my_notifications(session, db))


def test_mark_all_rejects_another_role(inbox):
    app, db = inbox
    with pytest.raises(app.HTTPException) as exc:
        app.mark_all_notifications_read(
            app.ReadAllNotificationsRequest(role="admin"), {"actorId": "me", "role": "owner"}, db,
        )
    assert exc.value.status_code == 403
