# SQLMesh Environment Management Workflow

A professional Python workflow for managing SQLMesh virtual data environments throughout their complete lifecycle. This repository provides tools for creating, inspecting, comparing, promoting, and cleaning up isolated development environments in SQLMesh data transformation projects.

## Overview

SQLMesh virtual environments are lightweight branches of your data warehouse that enable:
- **Isolated Development**: Test changes without affecting production data
- **Cost-Efficient**: Share unchanged physical data between environments
- **Safe Deployments**: Preview and validate changes before promoting to production
- **Team Collaboration**: Multiple developers working on separate features simultaneously

This workflow provides a structured, programmatic interface to SQLMesh's environment management capabilities.

## Domain

**Data Environment Management / DevOps** - Full lifecycle management of virtual data environments for SQLMesh data transformation projects.

## Features

### Core Capabilities

1. **Environment Creation** (`src/environments/create.py`)
   - Create new virtual environments from production or other base environments
   - Support for custom backfill ranges and selective model deployment
   - Automatic plan generation and application

2. **Environment Inspection** (`src/environments/inspect.py`)
   - List all active environments with metadata
   - Inspect individual environment details
   - View snapshot references and finalization status

3. **Cross-Environment Comparison** (`src/environments/compare.py`)
   - Row-level data comparison between environments
   - Schema diff detection (added/removed/modified columns)
   - Statistical summaries of data changes
   - Sample data preview for changed rows

4. **Production Promotion** (`src/environments/promote.py`)
   - Safe promotion of validated changes to production
   - Automated backfill planning and execution
   - Gap detection and prevention

5. **Environment Cleanup** (`src/environments/cleanup.py`)
   - Graceful environment invalidation
   - Synchronous and asynchronous cleanup modes
   - Bulk cleanup of expired environments

### CLI Tools

- **`scripts/manage_environment.py`**: Full-featured CLI for individual operations
- **`scripts/run_workflow.py`**: End-to-end workflow runner for complete lifecycle

### Utilities

- **Display Helpers** (`src/utils/display.py`): Rich console output formatting
- **Input Validation** (`src/utils/validation.py`): Robust parameter validation
- **Configuration Management** (`config/settings.py`): YAML-based workflow configuration

## Repository Structure

```
workflow-tobikodata-sqlmesh-environment-management/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Git ignore patterns
├── config/
│   ├── __init__.py
│   └── settings.py                    # Configuration management
├── src/
│   ├── __init__.py
│   ├── environments/                  # Core workflow modules
│   │   ├── __init__.py
│   │   ├── create.py                  # Environment creation
│   │   ├── inspect.py                 # Environment inspection
│   │   ├── compare.py                 # Data comparison
│   │   ├── promote.py                 # Production promotion
│   │   └── cleanup.py                 # Environment cleanup
│   └── utils/                         # Utility modules
│       ├── __init__.py
│       ├── display.py                 # Display formatting
│       └── validation.py              # Input validation
├── scripts/
│   ├── manage_environment.py          # Main CLI tool
│   └── run_workflow.py                # Full workflow runner
├── examples/
│   └── sushi_example.py               # Example using sushi demo
└── tests/
    ├── __init__.py
    └── test_validation.py             # Unit tests
```

## Installation

### Prerequisites

- Python 3.9 or higher (Python 3.13+ not yet supported by SQLMesh)
- SQLMesh >= 0.134.0
- A SQLMesh project (for testing, you can use the bundled sushi example)

### Setup

1. Clone this repository:
```bash
git clone <repository-url>
cd workflow-tobikodata-sqlmesh-environment-management
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start: CLI Tool

The `manage_environment.py` CLI provides access to all workflow operations:

#### Create an Environment
```bash
python scripts/manage_environment.py create \
    --name dev__feature_branch \
    --project /path/to/sqlmesh/project \
    --apply
```

#### List All Environments
```bash
python scripts/manage_environment.py list \
    --project /path/to/sqlmesh/project
```

#### Inspect an Environment
```bash
python scripts/manage_environment.py inspect \
    --name dev__feature_branch \
    --project /path/to/sqlmesh/project
```

#### Compare Environments
```bash
python scripts/manage_environment.py compare \
    --source dev__feature_branch \
    --target prod \
    --project /path/to/sqlmesh/project \
    --summary
```

#### Promote to Production
```bash
python scripts/manage_environment.py promote \
    --project /path/to/sqlmesh/project \
    --apply
```

#### Clean Up an Environment
```bash
python scripts/manage_environment.py cleanup \
    --name dev__feature_branch \
    --project /path/to/sqlmesh/project \
    --sync
```

### Full Workflow Runner

Run the complete lifecycle in one command:

```bash
python scripts/run_workflow.py \
    --project /path/to/sqlmesh/project \
    --env dev__feature_branch
```

This executes all five steps:
1. Create environment
2. List and inspect
3. Compare with production
4. Promote to production
5. Clean up

You can skip steps with flags:
```bash
python scripts/run_workflow.py \
    --project /path/to/sqlmesh/project \
    --env staging \
    --skip-promotion \
    --skip-cleanup
```

### Programmatic Usage

Import and use the workflow modules directly in your Python code:

```python
from sqlmesh.core.context import Context
from src.environments.create import create_environment
from src.environments.inspect import list_environments
from src.environments.compare import compare_environments
from src.environments.promote import promote_to_production
from src.environments.cleanup import invalidate_environment

# Initialize SQLMesh context
ctx = Context(paths="/path/to/project")

# Create a development environment
plan = create_environment(
    ctx,
    "dev__my_feature",
    no_prompts=True,
)
ctx.apply(plan)

# List all environments
envs = list_environments(ctx)
for env in envs:
    print(f"{env.name}: expires={env.expiration_ts}")

# Compare with production
diffs = compare_environments(
    ctx,
    source="dev__my_feature",
    target="prod",
    show=True,
)

# Promote to production
prod_plan = promote_to_production(ctx, no_prompts=True)
ctx.apply(prod_plan)

# Clean up
invalidate_environment(ctx, "dev__my_feature", sync=True)
```

## Configuration

### YAML Configuration File

Create a `workflow_config.yaml` file for default settings:

```yaml
project_path: "/path/to/sqlmesh/project"
gateway: null                          # Optional gateway name
default_environment: "dev"
create_from: "prod"                    # Base environment for new envs
ttl: "7d"                              # Time-to-live for dev environments
table_diff_limit: 20                   # Max rows in diff samples
table_diff_decimals: 3                 # Float comparison precision
auto_apply: false                      # Auto-apply plans without prompts
skip_tests: false                      # Skip unit tests during plans
select_models: null                    # Model filter patterns
```

Load configuration in your scripts:

```python
from config.settings import WorkflowConfig

config = WorkflowConfig.from_yaml("workflow_config.yaml")
print(config.project_path)
```

## Examples

### Sushi Demo Project

Run the included example using SQLMesh's sushi demo project:

```bash
python examples/sushi_example.py
```

This demonstrates:
- Creating a test environment
- Listing environments
- Inspecting environment details
- Cleaning up

### Custom Workflow Script

Create your own workflow script:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sqlmesh.core.context import Context
from src.environments.create import create_and_apply_environment
from src.environments.compare import compare_environments, summarize_comparison
from src.utils.display import display_comparison_summary
from config.settings import WorkflowConfig

# Load configuration
config = WorkflowConfig.from_yaml("config.yaml")
ctx = Context(paths=config.project_path)

# Create environment
create_and_apply_environment(ctx, "dev__test", config=config)

# Compare with production
diffs = compare_environments(
    ctx,
    source="dev__test",
    target="prod",
    limit=config.table_diff_limit,
    decimals=config.table_diff_decimals,
)

# Display results
summaries = summarize_comparison(diffs)
display_comparison_summary(summaries)
```

## Testing

Run the unit tests:

```bash
# Install pytest if not already installed
pip install pytest

# Run tests
pytest tests/ -v
```

Test coverage includes:
- Environment name validation
- Date format validation
- Model selection validation
- Production environment protection

## Key SQLMesh APIs Used

This workflow leverages the following SQLMesh APIs:

### Context APIs
- `Context.plan(environment, create_from, ...)` - Create environment plans
- `Context.apply(plan)` - Apply plans to materialize changes
- `Context.table_diff(source, target, ...)` - Compare data between environments
- `Context.invalidate_environment(name, sync)` - Mark environments for cleanup

### State Sync APIs
- `StateReader.get_environments_summary()` - List environment summaries
- `StateReader.get_environment(name)` - Retrieve environment details
- `StateReader.get_expired_environments()` - Find expired environments
- `StateReader.delete_expired_environments()` - Remove expired environments

## Best Practices

### Environment Naming

Use descriptive, hierarchical names:
```
dev__<feature_name>       # Development environments
staging__<version>        # Staging environments
qa__<test_suite>          # QA/testing environments
```

Names must:
- Start with a letter or underscore
- Contain only alphanumeric characters and underscores
- Not conflict with reserved names (`prod`, `production`)

### Workflow Guidelines

1. **Always Compare Before Promoting**: Use `compare_environments` to validate data changes before production promotion

2. **Use Skip Backfill for Testing**: When creating temporary test environments, use `skip_backfill=True` to avoid unnecessary data processing

3. **Clean Up Regularly**: Invalidate environments when no longer needed to prevent warehouse clutter

4. **Set TTLs**: Configure time-to-live values for development environments to enable automatic cleanup

5. **Use Sync Cleanup**: When cleaning up environments interactively, use `sync=True` to ensure immediate removal

## Troubleshooting

### Common Issues

**Issue**: `Environment not found` when inspecting
- **Solution**: Verify the environment name is correct and the environment has been created

**Issue**: `Cannot invalidate production environment`
- **Solution**: Production environments cannot be invalidated. Only invalidate dev/staging environments

**Issue**: `ImportError` for SQLMesh modules
- **Solution**: Ensure SQLMesh is installed: `pip install sqlmesh>=0.134.0`

**Issue**: Schema comparison shows unexpected changes
- **Solution**: Check SQLMesh fingerprinting - changes to model definitions create new versions

## Contributing

Contributions are welcome! Please ensure:
1. All new functions include comprehensive docstrings
2. Add unit tests for new validation logic
3. Follow the existing code structure and conventions
4. Update README.md with new features or usage patterns

## License

This workflow is provided as-is for use with SQLMesh projects. See SQLMesh documentation for SQLMesh-specific licensing.

## Additional Resources

- [SQLMesh Documentation](https://sqlmesh.readthedocs.io/)
- [SQLMesh GitHub Repository](https://github.com/TobikoData/sqlmesh)
- [Virtual Environments Guide](https://sqlmesh.readthedocs.io/en/latest/concepts/environments/)
- [Plan and Apply Workflow](https://sqlmesh.readthedocs.io/en/latest/concepts/plans/)

## Support

For issues specific to this workflow repository, please open an issue in the repository.

For SQLMesh-specific questions:
- SQLMesh Slack Community
- SQLMesh GitHub Issues
- SQLMesh Documentation

---

**Created for SQLMesh Environment Management**

This workflow simplifies the management of virtual data environments in SQLMesh, enabling teams to develop, test, and deploy data transformations with confidence.
