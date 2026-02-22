from __future__ import annotations

from pathlib import Path

from app.config import Config
from app.registry import RegistryStore
from app.user_db import USER_DB_SCHEMA_VERSION, init_user_db


class Runtime:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.registry = RegistryStore(config.db_registry_path)

    async def setup(self) -> None:
        await self.registry.init()

    async def ensure_user_db(self, telegram_user_id: int) -> Path:
        record = await self.registry.get_user(telegram_user_id)
        if record is None:
            user_db_path = self.config.user_db_dir / f"{telegram_user_id}.db"
            await init_user_db(user_db_path)
            await self.registry.upsert_user(
                telegram_user_id=telegram_user_id,
                db_path=user_db_path,
                schema_version=USER_DB_SCHEMA_VERSION,
            )
            return user_db_path

        user_db_path = Path(record["db_path"])
        await init_user_db(user_db_path)
        await self.registry.upsert_user(
            telegram_user_id=telegram_user_id,
            db_path=user_db_path,
            schema_version=USER_DB_SCHEMA_VERSION,
        )
        return user_db_path


_runtime: Runtime | None = None


def set_runtime(runtime: Runtime) -> None:
    global _runtime
    _runtime = runtime


def get_runtime() -> Runtime:
    if _runtime is None:
        raise RuntimeError("Runtime is not initialized")
    return _runtime

