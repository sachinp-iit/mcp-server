"""REST API client adapter for the RAG Agent."""

import asyncio
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class RESTClient:
    """Discover and execute RAG operations through the FastAPI RESTful API."""

    def __init__(
        self, base_url: str = "http://127.0.0.1:9001", api_key: str | None = None
    ):
        self.base_url = base_url
        self.api_key = api_key or os.getenv("API_KEY")
        self._operations: dict[str, dict] = {}

        if not self.api_key:
            raise RuntimeError("API_KEY is not configured.")

    def _request(self, method: str, path: str, body: dict | None = None):
        """Perform an authenticated HTTP request."""

        headers = {
            "X-API-Key": self.api_key,
            "Accept": "application/json",
        }

        data = None

        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")

        request = Request(
            url=f"{self.base_url}{path}",
            data=data,
            headers=headers,
            method=method,
        )

        try:
            with urlopen(request, timeout=120) as response:
                content = response.read()

                return json.loads(content) if content else None

        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"REST API Error ({error.code}): {detail}") from error

        except URLError as error:
            raise RuntimeError(
                f"Could not connect to REST API: {error.reason}"
            ) from error

    async def list_tools(self) -> list[dict]:
        """Discover available RAG operations from the FastAPI OpenAPI schema."""

        schema = await asyncio.to_thread(
            self._request,
            "GET",
            "/openapi.json",
        )

        tools = []

        for path, methods in schema.get("paths", {}).items():
            for method, operation in methods.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue

                if not path.startswith("/rag/"):
                    continue

                operation_id = operation.get("operationId")
                if not operation_id:
                    continue

                request_schema = {}
                request_body = operation.get("requestBody", {})
                content = request_body.get("content", {})
                json_content = content.get("application/json", {})
                schema_ref = json_content.get("schema", {})

                if "$ref" in schema_ref:
                    model_name = schema_ref["$ref"].split("/")[-1]
                    request_schema = (
                        schema.get("components", {})
                        .get("schemas", {})
                        .get(model_name, {})
                    )

                else:
                    request_schema = schema_ref

                self._operations[operation_id] = {
                    "path": path,
                    "method": method.upper(),
                }

                tools.append(
                    {
                        "name": operation_id,
                        "description": operation.get("summary", operation_id),
                        "inputSchema": request_schema,
                    }
                )

        return tools

    async def call_tool(self, name: str, arguments: dict):
        """Execute a discovered REST operation."""

        if name not in self._operations:
            raise ValueError(
                f"Unknown REST operation: {name}. Call list_tools() first."
            )

        operation = self._operations[name]

        return await asyncio.to_thread(
            self._request,
            operation["method"],
            operation["path"],
            arguments
            if operation["method"] in {"get", "post", "put", "patch", "delete"}
            else None,
        )
