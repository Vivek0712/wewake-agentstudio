"""
Simple JSON file storage for demo mode (library, marketplace, workflows).
Use when USE_LOCAL_STORAGE=1 to run without AWS.
"""
import os
import json
import uuid
import threading
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone

# Default path: data/demo_storage.json under backend
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_STORAGE_PATH = os.path.join(_BASE_DIR, "data", "demo_storage.json")


def _default_path():
    return os.environ.get("LOCAL_STORAGE_PATH", DEFAULT_STORAGE_PATH)


def _ensure_dir(path: str) -> None:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)


class LocalStorage:
    """Thread-safe JSON file storage for library, marketplace, and workflows."""

    def __init__(self, path: Optional[str] = None):
        self._path = path or _default_path()
        self._lock = threading.RLock()
        _ensure_dir(self._path)

    def _read(self) -> Dict[str, Any]:
        with self._lock:
            if not os.path.exists(self._path):
                return {"library": {}, "marketplace": {}, "workflows": {}}
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"library": {}, "marketplace": {}, "workflows": {}}

    def _write(self, data: Dict[str, Any]) -> None:
        with self._lock:
            _ensure_dir(self._path)
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, default=str)

    # --- Library: keyed by user_id -> item_id -> item ---
    def library_set(self, user_id: str, item_id: str, item: Dict[str, Any]) -> None:
        data = self._read()
        data.setdefault("library", {})
        if user_id not in data["library"]:
            data["library"][user_id] = {}
        data["library"][user_id][item_id] = item
        self._write(data)

    def library_get(self, user_id: str, item_id: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        return (data.get("library") or {}).get(user_id, {}).get(item_id)

    def library_list(self, user_id: str, item_type: Optional[str] = None) -> List[Dict[str, Any]]:
        data = self._read()
        items = list((data.get("library") or {}).get(user_id, {}).values())
        if item_type:
            items = [i for i in items if i.get("type") == item_type]
        return items

    def library_delete(self, user_id: str, item_id: str) -> bool:
        data = self._read()
        lib = data.get("library", {})
        if user_id not in lib or item_id not in lib[user_id]:
            return False
        del lib[user_id][item_id]
        if not lib[user_id]:
            del lib[user_id]
        self._write(data)
        return True

    # --- Marketplace: keyed by item_id (tool_id in API responses) ---
    def marketplace_set(self, item_id: str, item: Dict[str, Any]) -> None:
        data = self._read()
        data.setdefault("marketplace", {})
        data["marketplace"][item_id] = item
        self._write(data)

    def marketplace_get(self, item_id: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        return (data.get("marketplace") or {}).get(item_id)

    def marketplace_list(self, item_type: Optional[str] = None, status: Optional[str] = None, visibility: Optional[str] = None) -> List[Dict[str, Any]]:
        data = self._read()
        items = list((data.get("marketplace") or {}).values())
        if item_type:
            items = [i for i in items if i.get("type") == item_type]
        if status:
            items = [i for i in items if i.get("status") == status]
        if visibility == "public":
            items = [i for i in items if i.get("status") in ("public", "published")]
        return items

    def marketplace_delete(self, item_id: str) -> bool:
        data = self._read()
        m = data.get("marketplace", {})
        if item_id not in m:
            return False
        del m[item_id]
        self._write(data)
        return True

    # --- Workflows: keyed by user_id -> workflow_id -> workflow ---
    def workflow_set(self, user_id: str, workflow_id: str, workflow: Dict[str, Any]) -> None:
        data = self._read()
        data.setdefault("workflows", {})
        if user_id not in data["workflows"]:
            data["workflows"][user_id] = {}
        data["workflows"][user_id][workflow_id] = workflow
        self._write(data)

    def workflow_get(self, user_id: str, workflow_id: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        return (data.get("workflows") or {}).get(user_id, {}).get(workflow_id)

    def workflow_list(self, user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        data = self._read()
        items = list((data.get("workflows") or {}).get(user_id, {}).values())
        if status:
            items = [i for i in items if i.get("status") == status]
        return items

    def workflow_delete(self, user_id: str, workflow_id: str) -> bool:
        data = self._read()
        w = data.get("workflows", {})
        if user_id not in w or workflow_id not in w[user_id]:
            return False
        del w[user_id][workflow_id]
        if not w[user_id]:
            del w[user_id]
        self._write(data)
        return True


_storage: Optional[LocalStorage] = None


def get_local_storage(path: Optional[str] = None) -> LocalStorage:
    global _storage
    if _storage is None:
        _storage = LocalStorage(path=path)
    return _storage
