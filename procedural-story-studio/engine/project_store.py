"""Projects: story.json plus renders on disk, metadata in SQLite."""

from __future__ import annotations

import shutil
import sqlite3
import uuid
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from pydantic import ValidationError

from core.config import data_home
from core.exceptions import StudioError
from engine.models import Story


class ProjectStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or data_home()
        (self.root / "projects").mkdir(parents=True, exist_ok=True)
        self.database = self.root / "projects.db"
        self._execute(
            "CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, title TEXT, "
            "prompt TEXT, created TEXT, updated TEXT, last_video TEXT)")

    def _execute(self, sql: str, args: tuple = ()) -> list[sqlite3.Row]:
        with closing(sqlite3.connect(self.database)) as connection:
            connection.row_factory = sqlite3.Row
            with connection:
                return connection.execute(sql, args).fetchall()

    def folder(self, project_id: str) -> Path:
        if not project_id.isalnum():
            raise StudioError("Invalid project id.")
        return self.root / "projects" / project_id

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat(timespec="seconds")

    def create(self, story: Story) -> str:
        """Always makes a new project; existing ones are never overwritten."""
        project_id = uuid.uuid4().hex[:8]
        self.folder(project_id).mkdir(parents=True)
        now = self._now()
        self._execute("INSERT INTO projects VALUES (?,?,?,?,?,?)",
                      (project_id, story.title, story.prompt, now, now, ""))
        self.save(project_id, story)
        return project_id

    def save(self, project_id: str, story: Story) -> None:
        """Validate and save; the previous version is kept as story.backup.json."""
        story = Story.model_validate(story.model_dump())
        path = self.folder(project_id) / "story.json"
        if path.exists():
            shutil.copy2(path, path.with_name("story.backup.json"))
        temporary = path.with_suffix(".tmp")
        temporary.write_text(story.model_dump_json(indent=2), encoding="utf-8")
        temporary.replace(path)
        self._execute("UPDATE projects SET title=?, updated=? WHERE id=?",
                      (story.title, self._now(), project_id))

    def load(self, project_id: str) -> Story:
        path = self.folder(project_id) / "story.json"
        if not path.is_file():
            raise StudioError(f"No project '{project_id}'. Use 'list' to see projects.")
        try:
            return Story.model_validate_json(path.read_text(encoding="utf-8"))
        except ValidationError as error:
            raise StudioError(
                f"{path} is invalid. Restore story.backup.json. Details: {error}") from error

    def set_video(self, project_id: str, video: Path) -> None:
        self._execute("UPDATE projects SET last_video=? WHERE id=?", (str(video), project_id))

    def list(self) -> list[dict]:
        return [dict(r) for r in self._execute("SELECT * FROM projects ORDER BY updated DESC")]

    def delete(self, project_id: str) -> None:
        shutil.rmtree(self.folder(project_id), ignore_errors=True)
        self._execute("DELETE FROM projects WHERE id=?", (project_id,))
