"""
Marketplace service backed by local JSON file storage (demo mode).
Same interface as MarketplaceService; use when USE_LOCAL_STORAGE=1.
"""
import re
import uuid
from copy import deepcopy
from datetime import datetime
from typing import Dict, List, Optional, Any

from .local_storage import get_local_storage


def _sanitize_for_public(config: Dict[str, Any]) -> Dict[str, Any]:
    """Demo: deep copy only."""
    if not config:
        return {}
    return deepcopy(config)


class LocalMarketplaceService:
    def __init__(self):
        self._store = get_local_storage()

    def _item_for_api(self, item: Dict) -> Dict:
        """Ensure tool_id present for API compatibility."""
        out = deepcopy(item)
        if "tool_id" not in out and "item_id" in out:
            out["tool_id"] = out["item_id"]
        return out

    def publish_to_marketplace(self, user_id: str, item_data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            item_type = item_data.get("type")
            if item_type not in ("agent", "workflow"):
                return {"success": False, "error": f"Unsupported type: {item_type}. Supported types: agent, workflow"}

            content = item_data.get("content", {})
            name = item_data.get("name", f"Untitled {item_type.title()}")
            description = item_data.get("description", "")
            category = item_data.get("category", "Uncategorized")
            tags = item_data.get("tags", [])
            configuration = content.get("configuration", {})
            sanitized = _sanitize_for_public(configuration)

            placeholder_config = {}
            if isinstance(configuration, dict):
                for section in ("tools", "mcp", "memory"):
                    if isinstance(configuration.get(section), dict) and "placeholderConfig" in configuration[section]:
                        placeholder_config.setdefault(section, {})["placeholderConfig"] = configuration[section]["placeholderConfig"]

            safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
            if not safe_id:
                safe_id = str(uuid.uuid4())
            item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"

            item = {
                "tool_id": item_id,
                "item_id": item_id,
                "name": name,
                "description": description,
                "category": category,
                "tags": tags,
                "author": item_data.get("author", ""),
                "user_id": user_id,
                "version": item_data.get("version", "1.0.0"),
                "type": item_type,
                "configuration": sanitized,
                "placeholder_config": placeholder_config,
                "library_item_id": item_data.get("library_item_id"),
                "status": "published",
                "editable": False,
                "rating": 0,
                "downloads": 0,
                "created_at": item_data.get("created_at") or datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }
            self._store.marketplace_set(item_id, item)
            return {"success": True, "message": f"{item_type.title()} published to marketplace", "item_id": item_id}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_marketplace_item(self, item_id: str) -> Dict[str, Any]:
        try:
            item = self._store.marketplace_get(item_id)
            if not item:
                return {"success": False, "error": "Not found"}
            return {"success": True, "item": self._item_for_api(item)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_marketplace_items(self, filters: Dict) -> Dict[str, Any]:
        try:
            item_type = filters.get("type")
            status = filters.get("status")
            visibility = filters.get("visibility")
            items = self._store.marketplace_list(item_type=item_type, status=status, visibility=visibility)
            return {"success": True, "items": [self._item_for_api(i) for i in items], "count": len(items)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_marketplace(self, query: str, filters: Dict) -> Dict[str, Any]:
        try:
            result = self.list_marketplace_items(filters)
            if not result["success"]:
                return result
            items = result["items"]
            if query:
                q = query.lower()
                items = [
                    i for i in items
                    if q in (i.get("name") or "").lower()
                    or q in (i.get("description") or "").lower()
                    or any(q in (t or "").lower() for t in i.get("tags") or [])
                ]
            return {"success": True, "items": items, "count": len(items), "query": query}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def fork_marketplace_item(self, user_id: str, item_id: str, new_name: Optional[str]) -> Dict[str, Any]:
        try:
            item = self._store.marketplace_get(item_id)
            if not item:
                return {"success": False, "error": "Not found"}
            forked_id = f"fork_{item_id}_{user_id}_{uuid.uuid4().hex[:6]}"
            forked = {
                **deepcopy(item),
                "tool_id": forked_id,
                "item_id": forked_id,
                "name": new_name or f"Copy of {item.get('name', 'Item')}",
                "user_id": user_id,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }
            self._store.marketplace_set(forked_id, forked)
            return {"success": True, "message": "Forked", "item_id": forked_id, "forked_item": self._item_for_api(forked)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_user_items(self, user_id: str, visibility: Optional[str]) -> Dict[str, Any]:
        return {"success": True, "items": [], "count": 0}

    def update_marketplace_item(self, user_id: str, item_id: str, updates: Dict) -> Dict[str, Any]:
        try:
            item = self._store.marketplace_get(item_id)
            if not item:
                return {"success": False, "error": "Not found"}
            updated = {**item, **updates, "updated_at": datetime.utcnow().isoformat()}
            self._store.marketplace_set(item_id, updated)
            return {"success": True, "message": "Updated", "item": self._item_for_api(updated)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_marketplace_item(self, user_id: str, item_id: str) -> Dict[str, Any]:
        try:
            if not self._store.marketplace_get(item_id):
                return {"success": False, "error": "Not found"}
            self._store.marketplace_delete(item_id)
            return {"success": True, "message": "Deleted"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def like_item(self, user_id: str, item_id: str) -> Dict[str, Any]:
        return {"success": True, "message": "Liked (noop)"}

    def increment_downloads(self, item_id: str) -> None:
        try:
            item = self._store.marketplace_get(item_id)
            if item is not None:
                item["downloads"] = (item.get("downloads") or 0) + 1
                item["updated_at"] = datetime.utcnow().isoformat()
                self._store.marketplace_set(item_id, item)
        except Exception:
            pass

    def extract_agents_from_workflow(self, item_id: str) -> Dict[str, Any]:
        try:
            result = self.get_marketplace_item(item_id)
            if not result["success"]:
                return result
            marketplace_item = result["item"]
            if marketplace_item.get("type") != "workflow":
                return {"success": False, "error": "Item is not a workflow"}
            configuration = marketplace_item.get("configuration", {})
            agents = configuration.get("agents", [])
            if not agents:
                return {"success": False, "error": "No agents found in this workflow"}
            extracted = []
            for i, agent in enumerate(agents):
                agent_name = agent.get("name", f"Agent {i+1}")
                aid = f"agent_{item_id}_{i}_{uuid.uuid4().hex[:8]}"
                agent_item = {
                    "tool_id": aid,
                    "item_id": aid,
                    "name": agent_name,
                    "description": agent.get("description", f"Extracted from {marketplace_item.get('name', 'workflow')}"),
                    "type": "agent",
                    "category": marketplace_item.get("category", "Uncategorized"),
                    "tags": (marketplace_item.get("tags") or []) + ["extracted"],
                    "author": marketplace_item.get("author"),
                    "user_id": marketplace_item.get("user_id"),
                    "configuration": agent.get("public_configuration", agent),
                    "placeholder_config": agent.get("placeholder_config", {}),
                    "source_workflow_id": item_id,
                    "source_workflow_name": marketplace_item.get("name"),
                    "extracted_at": datetime.utcnow().isoformat(),
                    "status": "published",
                    "editable": False,
                    "rating": 0,
                    "downloads": 0,
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
                self._store.marketplace_set(aid, agent_item)
                extracted.append({"tool_id": aid, "name": agent_name, "description": agent_item["description"]})
            return {
                "success": True,
                "message": f"Successfully extracted {len(extracted)} agents from workflow",
                "extracted_agents": extracted,
                "source_workflow": {"tool_id": item_id, "name": marketplace_item.get("name")},
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
