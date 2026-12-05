"""Unit tests for human-readable presentation formatters."""

from github_mcp.formatters import (
    format_file_contents_text,
    format_ml_analysis_text,
    format_repositories_text,
    format_repository_details_text,
    format_repository_tree_text,
)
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


def test_format_repositories_text_with_items():
    repos = [
        RepositorySummary(
            id=1,
            name="Customer-Churn-Prediction",
            full_name="hamna-ali/Customer-Churn-Prediction",
            owner="hamna-ali",
            description="Telecom customer churn prediction with XGBoost",
            language="Python",
            default_branch="main",
            html_url="https://github.com/hamna-ali/Customer-Churn-Prediction",
            stargazers_count=12,
            forks_count=3,
            is_private=False,
        )
    ]
    filters = {"username": "hamna-ali", "name_filter": None, "language_filter": None}
    text = format_repositories_text(repos, count=1, filters=filters)

    assert "GitHub Repositories (1 found" in text
    assert "Customer-Churn-Prediction" in text
    assert "https://github.com/hamna-ali/Customer-Churn-Prediction" in text
    assert "Python" in text
    assert "12" in text  # stars
    assert "3" in text  # forks


def test_format_repositories_text_empty():
    text = format_repositories_text([], count=0, filters={"username": "user"})
    assert "No repositories found matching the specified criteria." in text


def test_format_repository_details_text():
    details = RepositoryDetails(
        id=42,
        name="Customer-Churn-Prediction",
        full_name="hamna-ali/Customer-Churn-Prediction",
        owner="hamna-ali",
        description="Machine learning model predicting customer churn",
        language="Python",
        default_branch="main",
        html_url="https://github.com/hamna-ali/Customer-Churn-Prediction",
        clone_url="https://github.com/hamna-ali/Customer-Churn-Prediction.git",
        stargazers_count=15,
        forks_count=4,
        open_issues_count=0,
        license_name="MIT",
        topics=["machine-learning", "xgboost", "churn-prediction"],
    )
    text = format_repository_details_text(details)

    assert "Repository Details: hamna-ali/Customer-Churn-Prediction" in text
    assert "Default Branch: main" in text
    assert "License: MIT" in text
    assert "machine-learning, xgboost, churn-prediction" in text
    assert "https://github.com/hamna-ali/Customer-Churn-Prediction" in text


def test_format_repository_tree_text_hierarchical():
    tree = RepositoryTree(
        owner="hamna-ali",
        repo="ML-Project",
        branch="main",
        tree_sha="sha999",
        truncated=False,
        total_items=4,
        items=[
            TreeItem(path="README.md", mode="100644", type="blob", size=500, sha="s1"),
            TreeItem(path="src", mode="040000", type="tree", sha="s2"),
            TreeItem(path="src/model.py", mode="100644", type="blob", size=2048, sha="s3"),
            TreeItem(path="data/raw.csv", mode="100644", type="blob", size=51200, sha="s4"),
        ],
    )
    text = format_repository_tree_text(tree)

    assert "Directory Tree: hamna-ali/ML-Project (branch: main — 4 items)" in text
    assert "README.md" in text
    assert "src/" in text
    assert "model.py" in text
    assert "2.0 KB" in text
    assert "50.0 KB" in text


def test_format_file_contents_text_and_truncation():
    normal_file = FileContent(
        path="src/model.py",
        name="model.py",
        size_bytes=100,
        content="import torch\nmodel = torch.nn.Linear(10, 2)\n",
        is_truncated=False,
        is_binary=False,
    )
    text_normal = format_file_contents_text(normal_file)
    assert text_normal == normal_file.content

    truncated_file = FileContent(
        path="data/huge.csv",
        name="huge.csv",
        size_bytes=100000,
        content="col1,col2\n1,2\n",
        is_truncated=True,
        is_binary=False,
    )
    text_truncated = format_file_contents_text(truncated_file)
    assert "File content truncated due to size limit" in text_truncated


def test_format_ml_analysis_text():
    analysis = MLRepositoryAnalysis(
        repository="hamna-ali/Customer-Churn-Prediction",
        analyzed_branch="main",
        is_ml_project=True,
        ml_confidence_score=0.94,
        problem_statement=AnalysisField(
            status="documented",
            details="Binary classification predicting telecom customer churn.",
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
            details="XGBoost ensemble classifier.",
            evidence=["src/train.py"],
        ),
        datasets=AnalysisField(
            status="inferred",
            details="Customer tabular CSV records.",
            evidence=["data/churn.csv"],
        ),
        training_pipeline=AnalysisField(
            status="documented",
            details="Cross-validated hyperparameter grid search.",
            evidence=["src/train.py"],
        ),
        evaluation_metrics=AnalysisField(
            status="documented",
            details="ROC-AUC 0.86, Precision 0.81, Recall 0.78.",
            evidence=["src/evaluate.py"],
        ),
        deployment_approach=AnalysisField(
            status="unverified",
            details="No Dockerfile or serving endpoint discovered.",
            evidence=[],
        ),
        key_files_found=["README.md", "requirements.txt", "src/train.py"],
        summary_notes="Verified ML classification project with solid documentation.",
    )
    text = format_ml_analysis_text(analysis)

    assert "ML REPOSITORY INTELLIGENCE REPORT" in text
    assert "hamna-ali/Customer-Churn-Prediction" in text
    assert "Confidence Score: 94%" in text
    assert "1. PROBLEM STATEMENT [DOCUMENTED]" in text
    assert "2. FRAMEWORKS & TOOLING" in text
    assert "scikit-learn" in text
    assert "xgboost" in text
    assert "3. MODEL ARCHITECTURE & BACKBONE [DOCUMENTED]" in text
    assert "4. DATASETS & DATA PIPELINE [INFERRED]" in text
    assert "5. TRAINING PIPELINE & EXPERIMENTS [DOCUMENTED]" in text
    assert "6. EVALUATION METRICS & BENCHMARKS [DOCUMENTED]" in text
    assert "7. DEPLOYMENT READINESS [UNVERIFIED]" in text
    assert "8. KEY CONFIGURATION & PIPELINE FILES" in text
