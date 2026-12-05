"""Presentation and human-readable text formatters for GitHub MCP Server results.

Provides clean, formatted ASCII/Markdown summaries alongside structured data for all 5 MCP tools:
- list_repositories: readable list with names, languages, stars, URLs, and descriptions
- get_repository_details: organized repository metadata summary
- get_repository_tree: indented hierarchical ASCII directory tree
- get_file_contents: readable decoded text/code with truncation notices
- analyze_ml_repository: sectioned ML architecture audit with evidence citations
"""

from typing import Any, Optional

from github_mcp.models import (
    AnalysisField,
    FileContent,
    MLRepositoryAnalysis,
    RepositoryDetails,
    RepositorySummary,
    RepositoryTree,
    TreeItem,
)


def format_repositories_text(
    repositories: list[RepositorySummary],
    count: Optional[int] = None,
    filters: Optional[dict[str, Any]] = None,
) -> str:
    """Format a list of repositories into a clean, human-readable summary list."""
    total = count if count is not None else len(repositories)
    lines: list[str] = []

    filter_desc = []
    if filters:
        if filters.get("username"):
            filter_desc.append(f"user: {filters['username']}")
        if filters.get("name_filter"):
            filter_desc.append(f"name: '{filters['name_filter']}'")
        if filters.get("language_filter"):
            filter_desc.append(f"language: {filters['language_filter']}")

    header = f"GitHub Repositories ({total} found"
    if filter_desc:
        header += f" | {', '.join(filter_desc)}"
    header += "):"
    lines.append(header)
    lines.append("=" * len(header))

    if not repositories:
        lines.append("No repositories found matching the specified criteria.")
        return "\n".join(lines)

    for i, repo in enumerate(repositories, start=1):
        lines.append(f"\n{i}. {repo.full_name or repo.name}")
        meta_parts = []
        if repo.language:
            meta_parts.append(f"Language: {repo.language}")
        meta_parts.append("Private" if getattr(repo, "is_private", False) else "Public")
        meta_parts.append(f"★ {repo.stargazers_count}")
        meta_parts.append(f"⑂ {repo.forks_count}")
        lines.append(f"   [{' | '.join(meta_parts)}]")

        if repo.description:
            lines.append(f"   Description: {repo.description.strip()}")
        if repo.html_url:
            lines.append(f"   URL: {repo.html_url}")
        if repo.default_branch:
            lines.append(f"   Default Branch: {repo.default_branch}")

    return "\n".join(lines)


def format_repository_details_text(details: RepositoryDetails) -> str:
    """Format complete repository metadata into an organized summary."""
    name = details.full_name or details.name
    lines = [
        f"Repository Details: {name}",
        "=" * (len(name) + 20),
    ]

    if details.description:
        lines.append(f"Description: {details.description.strip()}")
    else:
        lines.append("Description: (No description provided)")

    meta_line = []
    if details.language:
        meta_line.append(f"Primary Language: {details.language}")
    meta_line.append(
        f"Visibility: {'Private' if getattr(details, 'is_private', False) else 'Public'}"
    )
    if details.license_name:
        meta_line.append(f"License: {details.license_name}")
    meta_line.append(f"Default Branch: {details.default_branch}")
    lines.append(" | ".join(meta_line))

    lines.append(
        f"Stats: ★ {details.stargazers_count} stars | ⑂ {details.forks_count} forks | ⚠ {details.open_issues_count} open issues"
    )

    if details.topics:
        lines.append(f"Topics: {', '.join(details.topics)}")

    lines.append("\nURLs:")
    if details.html_url:
        lines.append(f"  • Web: {details.html_url}")
    if details.clone_url:
        lines.append(f"  • Clone: {details.clone_url}")

    timestamp_parts = []
    if details.created_at:
        timestamp_parts.append(f"Created: {details.created_at.split('T')[0]}")
    if details.updated_at:
        timestamp_parts.append(f"Updated: {details.updated_at.split('T')[0]}")
    if timestamp_parts:
        lines.append(f"Activity: {' | '.join(timestamp_parts)}")

    return "\n".join(lines)


def format_repository_tree_text(
    tree: RepositoryTree,
    max_display_items: int = 200,
) -> str:
    """Format repository tree items into an indented, hierarchical ASCII directory tree."""
    total = tree.total_items
    lines = [
        f"Directory Tree: {tree.owner}/{tree.repo} (branch: {tree.branch} — {total} items)",
        "=" * 60,
        ".",
    ]

    if not tree.items:
        lines.append("└── (Empty directory tree)")
        return "\n".join(lines)

    root: dict[str, Any] = {}

    for item in tree.items[:max_display_items]:
        parts = item.path.split("/")
        curr = root
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                curr[part] = item
            else:
                if part not in curr or not isinstance(curr[part], dict):
                    curr[part] = {}
                curr = curr[part]

    def _render_level(node: dict[str, Any], prefix: str = "") -> list[str]:
        output = []
        keys = sorted(
            node.keys(),
            key=lambda k: (0 if isinstance(node[k], dict) else 1, k.lower()),
        )
        for index, key in enumerate(keys):
            is_last = index == len(keys) - 1
            connector = "└── " if is_last else "├── "
            child_prefix = prefix + ("    " if is_last else "│   ")

            value = node[key]
            if isinstance(value, dict):
                output.append(f"{prefix}{connector}{key}/")
                output.extend(_render_level(value, child_prefix))
            else:
                item: TreeItem = value
                size_str = ""
                if item.size is not None and item.type == "blob":
                    if item.size < 1024:
                        size_str = f" ({item.size} B)"
                    elif item.size < 1024 * 1024:
                        size_str = f" ({item.size / 1024:.1f} KB)"
                    else:
                        size_str = f" ({item.size / (1024 * 1024):.1f} MB)"
                output.append(f"{prefix}{connector}{key}{size_str}")
        return output

    lines.extend(_render_level(root))

    if len(tree.items) > max_display_items:
        remaining = len(tree.items) - max_display_items
        lines.append(f"\n... and {remaining} more items (truncated for display).")

    return "\n".join(lines)


def format_file_contents_text(file_obj: FileContent) -> str:
    """Return decoded file content directly as readable text/code."""
    if file_obj.is_binary:
        return f"[Binary file: {file_obj.name} ({file_obj.size_bytes} bytes)]"
    if file_obj.is_truncated:
        return (
            f"{file_obj.content}\n\n"
            f"[Notice: File content truncated due to size limit. Displaying first {len(file_obj.content.encode('utf-8'))} bytes "
            f"of {file_obj.size_bytes} bytes total.]"
        )
    return file_obj.content


def format_ml_analysis_text(analysis: MLRepositoryAnalysis) -> str:
    """Format comprehensive ML portfolio analysis into clearly structured sections with evidence."""
    lines = [
        "=" * 78,
        f"ML REPOSITORY INTELLIGENCE REPORT: {analysis.repository}",
        "=" * 78,
        f"Classification: {'Verified Machine Learning Project' if analysis.is_ml_project else 'General Software Repository'}",
        f"Confidence Score: {int(analysis.ml_confidence_score * 100)}%",
    ]

    if analysis.summary_notes:
        lines.append(f"Summary: {analysis.summary_notes.strip()}")

    def _append_section(number: int, title: str, field: AnalysisField) -> None:
        status_label = field.status.upper()
        lines.append("\n" + "-" * 78)
        lines.append(f"{number}. {title.upper()} [{status_label}]")
        lines.append("-" * 78)
        lines.append(f"Summary:\n  {field.details.strip()}")
        if field.evidence:
            lines.append("Evidence:")
            for ev in field.evidence:
                lines.append(f"  • {ev}")
        else:
            lines.append("Evidence:\n  (No direct citations found)")

    # 1. Problem Statement
    _append_section(1, "Problem Statement", analysis.problem_statement)

    # 2. Frameworks & Tooling
    lines.append("\n" + "-" * 78)
    framework_count = len(analysis.frameworks)
    lines.append(f"2. FRAMEWORKS & TOOLING ({framework_count} detected)")
    lines.append("-" * 78)
    if analysis.frameworks:
        for fw in analysis.frameworks:
            verified_dep = (
                "Verified in dependencies" if fw.verified_in_dependencies else "Not in manifests"
            )
            doc_status = "Documented in README" if fw.mentioned_in_readme else "Undocumented"
            lines.append(f"  • {fw.name} ({fw.category}) [{verified_dep} | {doc_status}]")
            if fw.evidence:
                lines.append(f"    Evidence: {fw.evidence}")
    else:
        lines.append("  (No machine learning frameworks detected in manifests or documentation)")

    # 3. Model Architecture
    _append_section(3, "Model Architecture & Backbone", analysis.model_architecture)

    # 4. Datasets
    _append_section(4, "Datasets & Data Pipeline", analysis.datasets)

    # 5. Training Pipeline
    _append_section(5, "Training Pipeline & Experiments", analysis.training_pipeline)

    # 6. Evaluation Metrics
    _append_section(6, "Evaluation Metrics & Benchmarks", analysis.evaluation_metrics)

    # 7. Deployment Approach
    _append_section(7, "Deployment Readiness", analysis.deployment_approach)

    # 8. Key Configuration & Pipeline Files
    if analysis.key_files_found:
        lines.append("\n" + "-" * 78)
        lines.append(
            f"8. KEY CONFIGURATION & PIPELINE FILES ({len(analysis.key_files_found)} found)"
        )
        lines.append("-" * 78)
        for kf in analysis.key_files_found:
            lines.append(f"  • {kf}")

    lines.append("\n" + "=" * 78)
    return "\n".join(lines)
