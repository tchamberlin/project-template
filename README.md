# Project template

An opinionated, lifecycle-managed [Copier](https://copier.readthedocs.io/) template for:

- Python applications
- Python libraries
- Python applications with a Svelte 5 viewer

The generated repositories use uv, Hatch, Ruff, ty, pytest, Prek, mise, GitHub Actions, and Renovate. Toolchain versions are pinned instead of using moving `latest` aliases.

## Create a project

From a local checkout:

```bash
uvx copier copy /path/to/project-template /path/to/new-project
cd /path/to/new-project
mise run bootstrap
mise run check
```

Once this template has a Git remote and tagged releases:

```bash
uvx copier copy gh:OWNER/project-template my-project
```

## Update a generated project

Commit or stash local changes, then run:

```bash
uvx copier check-update
uvx copier update --defaults
```

Copier applies the template delta while preserving project-local evolution. Review update conflicts exactly as you would review merge conflicts. Do not edit `.copier-answers.yml` manually.

Renovate understands Copier answer files and can propose template-version updates after the template is published and tagged.

## Develop the template

```bash
uv sync
uv run pytest
```

The tests render every profile and validate its structure and configuration. Before tagging a release, also run `tests/smoke.sh` to install the generated dependencies and execute their real checks.

Use PEP 440-compatible tags such as `v0.1.0`; Copier selects stable tagged releases when updating projects.
