from __future__ import annotations

import asyncio

import pytest

from backend import app as api, db


@pytest.fixture
def isolated_store(tmp_path, monkeypatch):
    path = tmp_path / "user-settings.sqlite3"
    monkeypatch.setattr(db, "DB_PATH", path)
    return path


def test_mini_app_settings_are_saved_per_user(isolated_store):
    async def run():
        await db.init_db()
        await db.upsert_user(404, "trader", "Trader")
        user = {"id": 404}
        saved = await api.save_user_settings({
            "timezone": "Africa/Lagos",
            "risk_profile": "SAFE",
            "risk_pct": 0.75,
            "daily_trade_limit_enabled": False,
            "notifications_enabled": False,
            "default_pair": "EURUSD",
            "default_session": "London Only",
        }, user)
        assert saved["risk_pct"] == 0.75
        assert saved["notifications_enabled"] is False
        assert saved["default_pair"] == "EURUSD"
        assert saved["default_session"] == "London Only"
        assert saved["daily_trade_limit_enabled"] is False
        assert (await api.get_user_settings(user))["default_pair"] == "EURUSD"
        assert (await api.get_user_settings(user))["notifications_enabled"] is False

    asyncio.run(run())
