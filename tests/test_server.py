"""Tests for MCP server tool registration, routing, and error responses."""

from unittest import mock

import pytest

from github_mcp.errors import GitHubNotFoundError
from github_mcp.models import (
    AnalysisField,
    FileContent,
    FrameworkItem,
    MLRepositoryAnalysis,
    RepositoryDetails,
    RepositorySummary,
    RepositoryTree,
    TreeItem,
)
from github_mcp.server import create_server


def test_server_initialization_and_tool_registration(test_config):
    server = create_server(config=test_config)
    assert server.name == "github-mcp-server"

    tool_names = list(server._tool_manager._tools.keys())
    expected_tools = [
        "list_repositories",
        "get_repository_details",
        "get_repository_tree",
        "get_file_contents",
        "analyze_ml_repository",
    ]
    for tool in expected_tools:
        assert tool in tool_names, f"Expected tool '{tool}' not found in registered tools"


@pytest.mark.asyncio
async def test_server_list_repositories_tool_success(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["list_repositories"].fn

    mock_summary = RepositorySummary(
        id=1,
        name="test-repo",
        full_name="user/test-repo",
        owner="user",
        description="ML test repo",
        language="Python",
        default_branch="main",
        html_url="https://github.com/user/test-repo",
        is_private=False,
    )

    with mock.patch("github_mcp.server.GitHubClient") as mock_client_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.list_repositories.return_value = [mock_summary]
        mock_client_cls.return_value.__aenter__.return_value = mock_instance

        result = await tool_fn(name_filter="test", language_filter="Python")
        assert result["count"] == 1
        assert result["authenticated"] is True
        assert result["repositories"][0]["name"] == "test-repo"
        assert result["filters"]["name_filter"] == "test"

        # Verify human-readable text presentation
        assert "text" in result
        assert "formatted_text" in result
        assert result["text"] == result["formatted_text"]
        assert "test-repo" in result["text"]
        assert "https://github.com/user/test-repo" in result["text"]
        assert "Python" in result["text"]


@pytest.mark.asyncio
async def test_server_get_repository_details_tool_success(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["get_repository_details"].fn

    mock_details = RepositoryDetails(
        id=1,
        name="test-repo",
        full_name="user/test-repo",
        owner="user",
        description="ML test repo",
        language="Python",
        default_branch="main",
        html_url="https://github.com/user/test-repo",
        clone_url="https://github.com/user/test-repo.git",
        topics=["ml", "deep-learning"],
    )

    with mock.patch("github_mcp.server.GitHubClient") as mock_client_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.get_repository_details.return_value = mock_details
        mock_client_cls.return_value.__aenter__.return_value = mock_instance

        result = await tool_fn(owner="user", repo="test-repo")
        assert result["name"] == "test-repo"
        assert result["topics"] == ["ml", "deep-learning"]

        # Verify human-readable text presentation
        assert "text" in result
        assert "formatted_text" in result
        assert result["text"] == result["formatted_text"]
        assert "user/test-repo" in result["text"]
        assert "https://github.com/user/test-repo" in result["text"]
        assert "Default Branch: main" in result["text"]


@pytest.mark.asyncio
async def test_server_get_repository_tree_tool_success(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["get_repository_tree"].fn

    mock_tree = RepositoryTree(
        owner="user",
        repo="test-repo",
        branch="main",
        tree_sha="abc1234",
        truncated=False,
        total_items=3,
        items=[
            TreeItem(path="README.md", mode="100644", type="blob", size=1200, sha="sha1"),
            TreeItem(path="src", mode="040000", type="tree", sha="sha2"),
            TreeItem(path="src/main.py", mode="100644", type="blob", size=3400, sha="sha3"),
        ],
    )

    with mock.patch("github_mcp.server.GitHubClient") as mock_client_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.get_repository_tree.return_value = mock_tree
        mock_client_cls.return_value.__aenter__.return_value = mock_instance

        result = await tool_fn(owner="user", repo="test-repo")
        assert result["total_items"] == 3
        assert len(result["items"]) == 3

        # Verify human-readable indented ASCII tree presentation
        assert "text" in result
        assert "formatted_text" in result
        assert result["text"] == result["formatted_text"]
        assert "user/test-repo" in result["text"]
        assert "README.md" in result["text"]
        assert "src" in result["text"]
        assert "main.py" in result["text"]


@pytest.mark.asyncio
async def test_server_get_file_contents_tool_success(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["get_file_contents"].fn

    code_sample = 'import numpy as np\nprint("Hello World")\n'
    mock_file = FileContent(
        path="src/main.py",
        name="main.py",
        size_bytes=len(code_sample),
        content=code_sample,
        is_truncated=False,
        is_binary=False,
    )

    with mock.patch("github_mcp.server.GitHubClient") as mock_client_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.get_file_contents.return_value = mock_file
        mock_client_cls.return_value.__aenter__.return_value = mock_instance

        result = await tool_fn(owner="user", repo="test-repo", path="src/main.py")
        assert result["path"] == "src/main.py"
        assert result["content"] == code_sample

        # Verify human-readable text presentation returns decoded code
        assert "text" in result
        assert "formatted_text" in result
        assert result["text"] == result["formatted_text"]
        assert "import numpy as np" in result["text"]
        assert "print(" in result["text"]


@pytest.mark.asyncio
async def test_server_analyze_ml_repository_tool_success(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["analyze_ml_repository"].fn

    mock_analysis = MLRepositoryAnalysis(
        repository="user/test-repo",
        analyzed_branch="main",
        is_ml_project=True,
        ml_confidence_score=0.95,
        problem_statement=AnalysisField(
            status="documented",
            details="Binary classification of telecom customer churn.",
            evidence=["README.md"],
        ),
        frameworks=[
            FrameworkItem(
                name="scikit-learn",
                category="classical_ml",
                verified_in_dependencies=True,
                mentioned_in_readme=True,
                evidence="requirements.txt",
            ),
            FrameworkItem(
                name="xgboost",
                category="gradient_boosting",
                verified_in_dependencies=True,
                mentioned_in_readme=False,
                evidence="requirements.txt",
            ),
        ],
        model_architecture=AnalysisField(
            status="documented",
            details="XGBoost Classifier with tuned hyperparameters.",
            evidence=["src/train.py"],
        ),
        datasets=AnalysisField(
            status="documented",
            details="Customer tabular records with 20 features.",
            evidence=["data/churn.csv"],
        ),
        training_pipeline=AnalysisField(
            status="documented",
            details="Pipeline with standard scaler and 5-fold cross validation.",
            evidence=["src/train.py"],
        ),
        evaluation_metrics=AnalysisField(
            status="documented",
            details="ROC-AUC 0.88, precision 0.82, recall 0.79.",
            evidence=["src/evaluate.py"],
        ),
        deployment_approach=AnalysisField(
            status="unverified",
            details="No deployment artifacts found.",
            evidence=[],
        ),
        key_files_found=["README.md", "requirements.txt", "src/train.py"],
        summary_notes="Verified ML classification project.",
    )

    with mock.patch("github_mcp.server.MLRepositoryAnalyzer") as mock_analyzer_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.analyze.return_value = mock_analysis
        mock_analyzer_cls.return_value = mock_instance

        result = await tool_fn(owner="user", repo="test-repo")
        assert result["is_ml_project"] is True
        assert result["ml_confidence_score"] == 0.95

        # Verify human-readable text presentation has structured sections and status labels
        assert "text" in result
        assert "formatted_text" in result
        assert result["text"] == result["formatted_text"]
        assert "ML REPOSITORY INTELLIGENCE REPORT" in result["text"]
        assert "PROBLEM STATEMENT [DOCUMENTED]" in result["text"]
        assert "FRAMEWORKS & TOOLING" in result["text"]
        assert "scikit-learn" in result["text"]
        assert "xgboost" in result["text"]
        assert "MODEL ARCHITECTURE & BACKBONE [DOCUMENTED]" in result["text"]
        assert "DATASETS & DATA PIPELINE [DOCUMENTED]" in result["text"]
        assert "TRAINING PIPELINE & EXPERIMENTS [DOCUMENTED]" in result["text"]
        assert "EVALUATION METRICS & BENCHMARKS [DOCUMENTED]" in result["text"]
        assert "DEPLOYMENT READINESS [UNVERIFIED]" in result["text"]
        assert "KEY CONFIGURATION & PIPELINE FILES" in result["text"]


@pytest.mark.asyncio
async def test_server_get_file_contents_tool_error_handling(test_config):
    server = create_server(config=test_config)
    tool_fn = server._tool_manager._tools["get_file_contents"].fn

    with mock.patch("github_mcp.server.GitHubClient") as mock_client_cls:
        mock_instance = mock.AsyncMock()
        mock_instance.get_file_contents.side_effect = GitHubNotFoundError(
            "File not found: missing.py"
        )
        mock_client_cls.return_value.__aenter__.return_value = mock_instance

        result = await tool_fn(owner="user", repo="test-repo", path="missing.py")
        assert result["error"] is True
        assert "File not found" in result["message"]
        assert result["status_code"] == 404
        assert "text" in result
        assert "formatted_text" in result
        assert "Error:" in result["text"]
