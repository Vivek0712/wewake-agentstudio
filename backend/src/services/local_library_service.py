"""
Library service backed by local JSON file storage (demo mode).
Same interface as LibraryService; use when USE_LOCAL_STORAGE=1.
"""
import re
import uuid
from copy import deepcopy
from datetime import datetime
from typing import Dict, List, Optional, Any

from .local_storage import get_local_storage


def _sanitize_for_public(config: Dict[str, Any]) -> Dict[str, Any]:
    """Demo: deep copy only; full placeholder logic lives in LibraryService."""
    if not config:
        return {}
    return deepcopy(config)


class LocalLibraryService:
    def __init__(self):
        self._store = get_local_storage()

    def publish_to_library(self, user_id: str, item_data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            item_type = item_data.get("type")
            if item_type not in ("agent", "workflow"):
                return {"success": False, "error": f"Unsupported type: {item_type}. Supported types: agent, workflow"}

            content = item_data.get("content", {})
            name = item_data.get("name", f"Untitled {item_type.title()}")
            description = item_data.get("description", "")
            category = item_data.get("category", "Uncategorized")
            tags = item_data.get("tags", [])

            safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
            if not safe_id:
                safe_id = str(uuid.uuid4())
            item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"

            private_config = content.get("configuration", {})
            agents = content.get("agents", [])
            if agents and "agents" not in private_config:
                private_config = {**private_config, "agents": agents}

            public_config = _sanitize_for_public(private_config)

            placeholder_config = {}
            if isinstance(private_config, dict):
                if isinstance(private_config.get("tools"), dict) and "placeholderConfig" in private_config.get("tools", {}):
                    placeholder_config.setdefault("tools", {})["placeholderConfig"] = private_config["tools"]["placeholderConfig"]
                if isinstance(private_config.get("mcp"), dict) and "placeholderConfig" in private_config.get("mcp", {}):
                    placeholder_config.setdefault("mcp", {})["placeholderConfig"] = private_config["mcp"]["placeholderConfig"]
                if isinstance(private_config.get("memory"), dict) and "placeholderConfig" in private_config.get("memory", {}):
                    placeholder_config.setdefault("memory", {})["placeholderConfig"] = private_config["memory"]["placeholderConfig"]

            library_item = {
                "user_id": user_id,
                "item_id": item_id,
                "name": name,
                "description": description,
                "category": category,
                "tags": tags,
                "type": item_type,
                "status": "private",
                "author": item_data.get("author", ""),
                "version": item_data.get("version", "1.0.0"),
                "private_configuration": private_config,
                "public_configuration": public_config,
                "placeholder_config": placeholder_config,
                "content": content,
                "created_at": item_data.get("created_at") or datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "published_to_marketplace": False,
            }

            self._store.library_set(user_id, item_id, library_item)
            return {"success": True, "message": f"{item_type.title()} published to library", "item_id": item_id}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_library_items(self, user_id: str, item_type: Optional[str] = None) -> Dict[str, Any]:
        try:
            items = self._store.library_list(user_id, item_type)
            return {"success": True, "items": items, "count": len(items)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_library_item(self, user_id: str, item_id: str, include_private: bool = True) -> Dict[str, Any]:
        try:
            item = self._store.library_get(user_id, item_id)
            if not item:
                return {"success": False, "error": "Item not found"}
            item = deepcopy(item)
            if not include_private:
                item.pop("private_configuration", None)
                if "public_configuration" in item:
                    item["configuration"] = item.pop("public_configuration")
            return {"success": True, "item": item}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def update_library_item(self, user_id: str, item_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        try:
            current = self._store.library_get(user_id, item_id)
            if not current:
                return {"success": False, "error": "Item not found"}
            updated_item = {
                **current,
                **updates,
                "updated_at": datetime.utcnow().isoformat(),
            }
            if "private_configuration" in updates:
                updated_item["public_configuration"] = _sanitize_for_public(updates["private_configuration"])
            self._store.library_set(user_id, item_id, updated_item)
            return {"success": True, "message": "Item updated successfully", "item": updated_item}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_library_item(self, user_id: str, item_id: str) -> Dict[str, Any]:
        try:
            ok = self._store.library_delete(user_id, item_id)
            if not ok:
                return {"success": False, "error": "Item not found"}
            return {"success": True, "message": "Item deleted successfully"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_library_items(self, user_id: str, query: str = "", item_type: Optional[str] = None) -> Dict[str, Any]:
        try:
            result = self.list_library_items(user_id, item_type)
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
            return {"success": True, "items": items, "count": len(items)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def publish_to_marketplace_from_library(self, user_id: str, item_id: str, marketplace_service) -> Dict[str, Any]:
        try:
            result = self.get_library_item(user_id, item_id, include_private=False)
            if not result["success"]:
                return result
            library_item = result["item"]
            public_config = deepcopy(library_item.get("public_configuration", {}))
            if "agents" not in public_config and isinstance(library_item.get("content", {}).get("agents"), list):
                public_config["agents"] = library_item["content"]["agents"]

            marketplace_data = {
                "name": library_item.get("name"),
                "description": library_item.get("description"),
                "category": library_item.get("category"),
                "tags": library_item.get("tags", []),
                "type": library_item.get("type"),
                "author": library_item.get("author"),
                "version": library_item.get("version"),
                "library_item_id": item_id,
                "content": {"configuration": public_config},
            }
            marketplace_result = marketplace_service.publish_to_marketplace(user_id, marketplace_data)
            if marketplace_result["success"]:
                self.update_library_item(user_id, item_id, {
                    "published_to_marketplace": True,
                    "marketplace_item_id": marketplace_result["item_id"],
                    "published_at": datetime.utcnow().isoformat(),
                })
                return {
                    "success": True,
                    "message": f"{library_item.get('type', 'Item')} published to marketplace",
                    "marketplace_item_id": marketplace_result["item_id"],
                    "published": True,
                }
            return marketplace_result
        except Exception as e:
            return {"success": False, "error": str(e)}

    def unpublish_from_marketplace(self, user_id: str, item_id: str, marketplace_service) -> Dict[str, Any]:
        try:
            result = self.get_library_item(user_id, item_id)
            if not result["success"]:
                return result
            library_item = result["item"]
            if not library_item.get("published_to_marketplace"):
                return {"success": False, "error": "Item is not published to marketplace"}
            self.update_library_item(user_id, item_id, {
                "published_to_marketplace": False,
                "marketplace_item_id": "",
                "unpublished_at": datetime.utcnow().isoformat(),
            })
            return {"success": True, "message": "Unpublished from marketplace", "unpublished": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def extract_agents_from_workflow(self, user_id: str, workflow_item_id: str) -> Dict[str, Any]:
        try:
            result = self.get_library_item(user_id, workflow_item_id, include_private=True)
            if not result["success"]:
                return result
            workflow_item = result["item"]
            if workflow_item.get("type") != "workflow":
                return {"success": False, "error": "Item is not a workflow"}
            configuration = workflow_item.get("private_configuration", {})
            agents = configuration.get("agents", [])
            if not agents:
                return {"success": False, "error": "No agents found in this workflow"}
            extracted = []
            for i, agent in enumerate(agents):
                agent_name = agent.get("name", f"Agent {i+1}")
                safe_id = re.sub(r"[^a-zA-Z0-9_]+", "_", agent_name.strip().lower()).strip("_") or f"agent_{uuid.uuid4().hex[:8]}"
                agent_item_id = f"{safe_id}_{uuid.uuid4().hex[:8]}"
                agent_item = {
                    "user_id": user_id,
                    "item_id": agent_item_id,
                    "name": agent_name,
                    "description": agent.get("description", f"Extracted from {workflow_item.get('name', 'workflow')}"),
                    "type": "agent",
                    "category": workflow_item.get("category", "Uncategorized"),
                    "tags": (workflow_item.get("tags") or []) + ["extracted"],
                    "author": workflow_item.get("author"),
                    "version": "1.0.0",
                    "private_configuration": agent.get("private_configuration", agent),
                    "public_configuration": agent.get("public_configuration", {}),
                    "placeholder_config": agent.get("placeholder_config", {}),
                    "source_workflow_id": workflow_item_id,
                    "source_workflow_name": workflow_item.get("name"),
                    "extracted_at": datetime.utcnow().isoformat(),
                    "published_to_marketplace": False,
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
                self._store.library_set(user_id, agent_item_id, agent_item)
                extracted.append({"item_id": agent_item_id, "name": agent_name, "description": agent_item["description"]})
            return {
                "success": True,
                "message": f"Successfully extracted {len(extracted)} agents from workflow",
                "extracted_agents": extracted,
                "source_workflow": {"item_id": workflow_item_id, "name": workflow_item.get("name")},
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
