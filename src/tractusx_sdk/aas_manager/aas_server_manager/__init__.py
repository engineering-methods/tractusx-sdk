"""AAS HTTP Client Package."""

import importlib.metadata
from datetime import UTC, datetime

from aas_server_manager.classes.server_manager import ServerManager
from aas_server_manager.utilities.version_check import check_for_update

__copyright__ = f"Copyright (C) {datetime.now(tz=UTC).year} :em engineering methods AG. All rights reserved."
__author__ = "Daniel Klein"

try:
    __license__ = "MIT"
    __version__ = importlib.metadata.version(__name__)
except importlib.metadata.PackageNotFoundError:
    __version__ = "0.0.0-dev"

__project__ = "aas-server-manager"
__package__ = "aas-server-manager"

check_for_update()

__all__ = ["ServerManager"]
