#!/usr/bin/env python3
"""Runner script for GitHub MCP Server skill operations.

Demonstrates and executes core tools: list_repositories, get_repository_details,
get_repository_tree, get_file_contents, and analyze_ml_repository.

Usage:
    python scripts/run.py --action list --username hamna-ali
    python scripts/run.py --action details --owner hamna-ali --repo Customer-Churn-Prediction
    python scripts/run.py --action tree --owner hamna-ali --repo Customer-Churn-Prediction
    python scripts/run.py --action analyze --owner hamna-ali --repo Customer-Churn-Prediction
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Add project root to sys.path so github_mcp can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

try:
    from github_mcp.server import create_server
except ImportError:
    create_server = None


async def run_tool(action: str, **kwargs) -> dict:
    if create_server is None:
        return {"error": True, "message": "github_mcp package not found in Python path."}

    server = create_server()
    tools = server._tool_manager._tools

    if action == "list":
        fn = tools["list_repositories"].fn
        return await fn(
            username=kwargs.get("username"),
            name_filter=kwargs.get("name_filter"),
            language_filter=kwargs.get("language_filter"),
            per_page=kwargs.get("per_page", 20),
        )
    elif action == "details":
        fn = tools["get_repository_details"].fn
        return await fn(owner=kwargs["owner"], repo=kwargs["repo"])
    elif action == "tree":
        fn = tools["get_repository_tree"].fn
        return await fn(owner=kwargs["owner"], repo=kwargs["repo"], recursive=True)
    elif action == "file":
        fn = tools["get_file_contents"].fn
        return await fn(owner=kwargs["owner"], repo=kwargs["repo"], path=kwargs.get("path", "README.md"))
    elif action == "analyze":
        fn = tools["analyze_ml_repository"].fn
        return await fn(owner=kwargs["owner"], repo=kwargs["repo"])
    else:
        return {"error": True, "message": f"Unknown action: {action}"}


def main():
    parser = argparse.ArgumentParser(description="GitHub MCP Server Skill Runner")
    parser.add_argument("--action", choices=["list", "details", "tree", "file", "analyze"], default="list")
    parser.add_argument("--username", type=str, default="hamna-ali")
    parser.add_argument("--owner", type=str, default="hamna-ali")
    parser.add_argument("--repo", type=str, default="Customer-Churn-Prediction")
    parser.add_argument("--path", type=str, default="README.md")
    parser.add_argument("--name-filter", type=str, default=None)
    parser.add_argument("--language-filter", type=str, default=None)
    args = parser.parse_args()

    result = asyncio.run(
        run_tool(
            action=args.action,
            username=args.username,
            owner=args.owner,
            repo=args.repo,
            path=args.path,
            name_filter=args.name_filter,
            language_filter=args.language_filter,
        )
    )

    if "formatted_text" in result:
        print(result["formatted_text"])
    elif "text" in result:
        print(result["text"])
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
