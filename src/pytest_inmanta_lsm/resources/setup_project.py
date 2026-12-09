"""
Pytest Inmanta LSM

:copyright: 2020 Inmanta
:contact: code@inmanta.com
:license: Inmanta EULA
"""

import logging
import os
import pathlib
import sys
from typing import List

from inmanta import env, module

# The project_path has to be provided in env var
project_path = pathlib.Path(os.environ["PROJECT_PATH"])

stream_handler = logging.StreamHandler(stream=sys.stdout)
stream_handler.setLevel(logging.DEBUG)

logging.root.handlers = []
logging.root.addHandler(stream_handler)
logging.root.setLevel(logging.DEBUG)

LOGGER = logging.getLogger(project_path.name)


# Create the project object, this is the folder we sent to the orchestrator
project = module.Project(str(project_path), venv_path=str(project_path / ".env"))

# Make sure the virtual environment is ready
if not project.is_using_virtual_env():
    project.use_virtual_env()

v2_modules: List[module.ModuleV2] = []
# Discover all modules in the libs folder and install the v2 ones
for dir in (project_path / "libs").iterdir():
    if not dir.is_dir():
        # Not a directory, we don't care about this
        continue

    # Load the module
    LOGGER.info(f"Trying to load module at {dir}")
    mod = module.Module.from_path(str(dir))

    if mod is None:
        # This is not a module
        LOGGER.warning(f"Directory at {dir} is not a module")
        continue

    if not isinstance(mod, module.ModuleV2):
        # The compiler loads V1 modules from libs directly, on the orchestrators that still support them
        LOGGER.warning(
            f"Directory at {dir} is a V1 module, it is not installed. V1 modules only load on orchestrators that support"
            " them: upgrade to pytest-inmanta 5 and convert your own V1 modules with `inmanta module v1tov2`."
        )
        continue

    v2_modules.append(mod)
    LOGGER.info(f"Module {mod.name} is v2, we will attempt to install it")

# Install all v2 modules in editable mode using the project's configured package sources
if v2_modules:
    LOGGER.info(f"Installing modules from source: {[mod.name for mod in v2_modules]}")
    paths = [env.LocalPackagePath(mod.path, editable=True) for mod in v2_modules]
    project.virtualenv.install_for_config([], project.metadata.pip, paths=paths)

# Install all other dependencies
LOGGER.info("Installing other project dependencies")
project.install_modules()
