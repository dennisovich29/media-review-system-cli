# Test Suite

Comprehensive pytest test suite with 70%+ coverage.

## Running Tests

**Run all tests:**
```bash
uv run pytest
```

**Run with coverage report:**
```bash
uv run pytest --cov=src --cov-report=html
```

**Run specific test file:**
```bash
uv run pytest tests/test_models.py
```

**Run specific test class:**
```bash
uv run pytest tests/test_models.py::TestUser
```

**Run specific test:**
```bash
uv run pytest tests/test_models.py::TestUser::test_user_creation
```

**Run with markers:**
```bash
uv run pytest -m unit
```

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── test_models.py           # Domain model tests (User, Media, Review)
├── test_factory.py          # Factory pattern tests
├── test_services.py         # Service layer tests
├── test_utils.py            # Utility module tests
└── README.md               # This file
```

## Coverage Target

- **Minimum Coverage:** 70%
- **Focus Areas:**
  - Models: 90%+ (business logic)
  - Services: 70%+ (with mocked DB)
  - Utils: 80%+ (pure functions)
  - Factories: 85%+ (DI patterns)

## Test Categories

**Unit Tests:** Test individual functions/methods in isolation
- Models (User, Media, Review, MediaFactory)
- Utils (cache_config, helpers)
- Factories (ServiceFactory, ReportFactory)

**Integration Tests:** Test interactions between components (future)
- Service layer with database
- Cache integration
- Observer pattern flows

## Viewing Coverage Report

After running tests with coverage:
```bash
# Terminal report
uv run pytest --cov=src --cov-report=term-missing

# HTML report (open in browser)
uv run pytest --cov=src --cov-report=html
start htmlcov/index.html  # Windows
```

## Adding New Tests

1. Create test file: `tests/test_<module>.py`
2. Add test class: `class Test<Feature>`
3. Write tests: `def test_<scenario>()`
4. Use fixtures from `conftest.py`
5. Mock external dependencies (DB, Redis)

## Dependencies

Add test dependencies to `pyproject.toml`:
```toml
[project.optional-dependencies]
test = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "pytest-mock>=3.12.0"
]
```

Then install:
```bash
uv sync --extra test
```
