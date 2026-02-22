from pathlib import Path

import pytest

from app.config import Config
from app.runtime import Runtime


@pytest.mark.asyncio
async def test_runtime_creates_separate_db_for_each_user(tmp_path: Path) -> None:
    config = Config(
        bot_token="test-token",
        db_registry_path=tmp_path / "registry.db",
        user_db_dir=tmp_path / "users",
        timezone="Europe/Moscow",
    )
    runtime = Runtime(config)
    await runtime.setup()

    db_1 = await runtime.ensure_user_db(111)
    db_2 = await runtime.ensure_user_db(222)
    db_1_repeat = await runtime.ensure_user_db(111)

    assert db_1 != db_2
    assert db_1 == db_1_repeat
    assert db_1.exists()
    assert db_2.exists()

