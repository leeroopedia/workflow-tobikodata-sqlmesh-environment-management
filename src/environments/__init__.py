"""Environment lifecycle management modules.

This package provides functions for each step of the environment
management workflow:
    - create: Create new virtual environments
    - inspect: List and inspect existing environments
    - compare: Cross-environment data comparison
    - promote: Promote changes to production
    - cleanup: Invalidate and clean up environments
"""

from src.environments.create import create_environment
from src.environments.inspect import list_environments, inspect_environment
from src.environments.compare import compare_environments
from src.environments.promote import promote_to_production
from src.environments.cleanup import invalidate_environment, cleanup_environments
