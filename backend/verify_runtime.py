"""Runtime verification script for CrowdSense FastAPI application.

Tests:
1. Application import
2. Environment configuration
3. Lifespan startup
4. HTTP requests to live server:
   - /health
   - /ready
   - /docs
   - /openapi.json
5. Router and endpoint inventory
6. Lifespan shutdown
"""

import asyncio
import json
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import uvicorn

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))



def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_probe(port: int):
    base_url = f"http://127.0.0.1:{port}"
    results = {}

    endpoints = [
        ("/health", 200),
        ("/ready", 200),
        ("/docs", 200),
        ("/openapi.json", 200),
    ]

    for path, expected_status in endpoints:
        url = f"{base_url}{path}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CrowdSense-Probe"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                status = resp.status
                headers = dict(resp.headers)
                body = resp.read().decode("utf-8")
                
                parsed_json = None
                if "application/json" in headers.get("content-type", ""):
                    try:
                        parsed_json = json.loads(body)
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        parsed_json = None

                results[path] = {
                    "status": status,
                    "expected_status": expected_status,
                    "passed": status == expected_status,
                    "content_type": headers.get("content-type"),
                    "request_id": headers.get("x-request-id"),
                    "json": parsed_json,
                    "body_snippet": body[:200] if not parsed_json else None,
                }
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            results[path] = {
                "status": None,
                "expected_status": expected_status,
                "passed": False,
                "error": str(e),
            }


    return results


async def main():
    print("=== Step 1: Testing Application Import ===")
    from backend.app.core.config import settings
    from backend.app.main import app
    print(f"App Title: {app.title}")
    print(f"Environment: {settings.APP_ENV}")
    print(f"Debug Mode: {settings.DEBUG}")

    # Inspect routes safely
    route_paths = []
    for r in app.routes:
        if hasattr(r, "path"):
            route_paths.append(r.path)
        elif hasattr(r, "routes"):
            for sub_r in r.routes:
                if hasattr(sub_r, "path"):
                    route_paths.append(sub_r.path)
    print(f"Total registered route paths: {len(route_paths)}")


    port = find_free_port()
    print(f"\n=== Step 2: Bootstrapping Uvicorn Server on 127.0.0.1:{port} ===")

    config = uvicorn.Config(
        app=app,
        host="127.0.0.1",
        port=port,
        log_level="info",
        access_log=False,
    )
    server = uvicorn.Server(config)

    # Start server in thread
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()

    # Wait for server to become ready
    max_wait = 15.0
    start_time = time.time()
    server_ready = False
    while time.time() - start_time < max_wait:
        if server.started:
            server_ready = True
            break
        await asyncio.sleep(0.2)

    if not server_ready:
        print("ERROR: Server failed to start within timeout!")
        server.should_exit = True
        sys.exit(1)

    print("Server successfully started and lifespan initialized!")

    print("\n=== Step 3: Probing Endpoints via HTTP ===")
    results = run_probe(port)

    all_passed = True
    for path, res in results.items():
        if res.get("passed"):
            print(f"[PASS] {path} -> HTTP {res['status']} (X-Request-ID: {res.get('request_id')})")
            if res.get("json"):
                print(f"       Payload: {json.dumps(res['json'], indent=2)[:200]}...")
        else:
            all_passed = False
            print(f"[FAIL] {path} -> Error: {res.get('error') or res.get('status')}")

    print("\n=== Step 4: Graceful Server Shutdown ===")
    server.should_exit = True
    server_thread.join(timeout=5)
    print(f"Server shutdown clean: {not server_thread.is_alive()}")

    if not all_passed:
        print("\nProbe failed!")
        sys.exit(1)
    else:
        print("\nAll runtime probes passed successfully!")
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
