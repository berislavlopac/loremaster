dotenv-filename := ".env"

# List available recipes.
help:
    @just --list --unsorted

# Run unit tests.
test:
    uv run pytest tests/unit/ --spec

# Run unit tests with coverage report.
test-cov:
    uv run pytest tests/unit/ --cov --spec

# Run linting and formating checks.
lint:
    uv run deptry .
    uv run ruff format --check .
    uv run ruff check .

# Run static typing analysis.
type:
    uv run mypy --install-types --non-interactive

# Run security checks.
safety:
    uvx vulture --min-confidence 100 loremaster/
    uvx radon mi --show --multi --min B loremaster/
    uvx complexipy --details low loremaster/

# Run all checks.
check: lint safety type

# Reformat the code using isort and ruff.
[confirm]
reformat:
    uv run ruff format .
    uv run ruff check --select I --fix .

# Serve documentation website for development purposes
docs:
    uv run mkdocs serve

# Extract current production requirements. Save to a file by appending `> requirements.txt`.
reqs:
    uv export --no-default-groups

# Run the local server.
run:
    uv run streamlit run streamlit_app.py
