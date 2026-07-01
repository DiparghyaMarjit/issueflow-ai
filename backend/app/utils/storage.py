"""Shared utility functions."""

import re
import uuid


def generate_storage_key(task_id: uuid.UUID, file_name: str) -> str:
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", file_name)
    return f"tasks/{task_id}/{uuid.uuid4()}/{safe_name}"
