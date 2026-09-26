dotenv-filename := ".env"

# List available recipes.
help:
    @just --list --unsorted

# Install or update dependencies.
sync:
    uv sync --all-groups

# Run unit tests.
test *args:
    uv run pytest tests/unit/ --spec {{args}}

# Run unit tests with coverage report.
test-cov:
    uv run pytest tests/unit/ --cov --spec

# Run linting and formating checks.
lint:
    uv run deptry src
    uv run ruff format --check .
    uv run ruff check .

# Run static typing analysis.
type:
    uv run mypy

# Run code quality checks.
safety:
    uvx vulture --min-confidence 100 src/
    uvx radon mi --show --multi --min B src/
    uvx complexipy --quiet src/

# Run all checks.
check: lint safety type

# Send one line to the narrator's model and print its reply.
try-model *line:
    uv run python scripts/try_model.py {{quote(line)}}

# Reformat the code using isort and ruff.
[confirm]
reformat:
    uv run ruff format .
    uv run ruff check --select I --fix .
