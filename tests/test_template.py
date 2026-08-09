from __future__ import annotations

import json
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml
from copier import run_copy, run_update

TEMPLATE_ROOT = Path(__file__).parents[1]
PROFILES = ("python-app", "python-library", "python-svelte-app")


def test_template_owner_defaults() -> None:
    config = yaml.safe_load((TEMPLATE_ROOT / "copier.yml").read_text())

    assert config["author_name"]["default"] == "Thomas Chamberlin"
    assert config["author_email"]["default"] == "hello@thomaschamberlin.com"


def render(tmp_path: Path, project_type: str) -> Path:
    destination = tmp_path / project_type
    run_copy(
        str(TEMPLATE_ROOT),
        destination,
        data={
            "project_name": "Example Project",
            "project_slug": "example-project",
            "description": "Rendered template fixture",
            "project_type": project_type,
            "author_name": "Example Author",
            "author_email": "author@example.com",
            "license": "MIT",
        },
        defaults=True,
        quiet=True,
    )
    return destination


@pytest.mark.parametrize("project_type", PROFILES)
def test_profile_renders_valid_configuration(tmp_path: Path, project_type: str) -> None:
    project = render(tmp_path, project_type)

    pyproject = tomllib.loads((project / "pyproject.toml").read_text())
    prek = tomllib.loads((project / "prek.toml").read_text())
    mise = tomllib.loads((project / "mise.toml").read_text())
    workflow = yaml.safe_load((project / ".github/workflows/ci.yml").read_text())
    renovate = json.loads((project / "renovate.json").read_text())

    assert pyproject["project"]["name"] == "example-project"
    assert pyproject["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == ["src/example_project"]
    assert prek["repos"]
    assert mise["tools"]["python"] == "3.12"
    assert workflow["jobs"]["quality"]
    assert renovate["extends"] == ["config:recommended"]
    assert (project / "src/example_project/__init__.py").is_file()
    assert (project / "tests/test_package.py").is_file()

    has_viewer = (project / "viewer").exists()
    assert has_viewer is (project_type == "python-svelte-app")
    assert (project / "src/example_project/cli.py").exists() is (project_type != "python-library")

    unresolved = re.compile(r"\[\[\s+\w|\[%\s+(?:if|endif)")
    for path in project.rglob("*"):
        if path.is_file():
            assert unresolved.search(path.read_text()) is None, path


def test_answers_record_template_source(tmp_path: Path) -> None:
    project = render(tmp_path, "python-app")
    answers = yaml.safe_load((project / ".copier-answers.yml").read_text())

    assert answers["project_type"] == "python-app"
    assert "_src_path" in answers


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def test_generated_project_accepts_template_updates_without_losing_local_changes(tmp_path: Path) -> None:
    template = tmp_path / "template"
    shutil.copytree(
        TEMPLATE_ROOT,
        template,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "uv.lock"),
    )
    git(template, "init", "--quiet")
    git(template, "config", "user.name", "Template Test")
    git(template, "config", "user.email", "template@example.com")
    git(template, "add", ".")
    git(template, "commit", "--quiet", "-m", "template v1")
    git(template, "tag", "v1.0.0")

    project = tmp_path / "project"
    run_copy(
        str(template),
        project,
        data={"project_name": "Update Fixture", "project_slug": "update-fixture"},
        defaults=True,
        quiet=True,
    )
    readme = project / "README.md"
    readme.write_text(readme.read_text() + "\nLocal project note.\n")
    git(project, "init", "--quiet")
    git(project, "config", "user.name", "Template Test")
    git(project, "config", "user.email", "template@example.com")
    git(project, "add", ".")
    git(project, "commit", "--quiet", "-m", "local project")

    template_readme = template / "template/README.md.jinja"
    template_readme.write_text(template_readme.read_text() + "\nTemplate v2 note.\n")
    git(template, "add", ".")
    git(template, "commit", "--quiet", "-m", "template v2")
    git(template, "tag", "v1.1.0")

    run_update(project, defaults=True, overwrite=True, quiet=True)

    updated = readme.read_text()
    assert "Local project note." in updated
    assert "Template v2 note." in updated
