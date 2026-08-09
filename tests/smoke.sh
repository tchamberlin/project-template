#!/usr/bin/env bash
set -euo pipefail

template_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
smoke_root=$(mktemp -d)
trap 'rm -rf "$smoke_root"' EXIT

for profile in python-app python-library python-svelte-app; do
  destination="$smoke_root/$profile"
  uv run --project "$template_root" copier copy --defaults \
    --data project_name="Smoke $profile" \
    --data project_slug="smoke-$profile" \
    --data project_type="$profile" \
    "$template_root" "$destination"

  (
    cd "$destination"
    export UV_PROJECT_ENVIRONMENT="$destination/.venv"

    uv sync
    uv run ruff check .
    uv run ruff format --check .
    uv run ty check
    uv run pytest
    uvx "prek==0.4.12" validate-config prek.toml

    if [[ "$profile" == python-svelte-app ]]; then
      pnpm --dir viewer install
      pnpm --dir viewer run lint
      pnpm --dir viewer run format:check
      pnpm --dir viewer run check
      pnpm --dir viewer run test
      pnpm --dir viewer run build
    fi

    git init --quiet
    git add .
    uvx "prek==0.4.12" run --all-files
  )
done
