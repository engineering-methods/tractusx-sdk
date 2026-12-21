#################################################################################
# Copyright (c) 2026 :em engineering methods AG
#
# This program and the accompanying materials are made available under the
# terms of the Apache License, Version 2.0 which is available at
# https://www.apache.org/licenses/LICENSE-2.0.
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language
# governing permissions and limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0
#################################################################################

"""AAS HTTP Client Package."""

import importlib.metadata
from datetime import UTC, datetime

from tractusx_sdk.aas_server_manager.classes.server_manager import ServerManager
from tractusx_sdk.aas_server_manager.utilities.version_check import check_for_update

__copyright__ = f"Copyright (C) {datetime.now(tz=UTC).year} :em engineering methods AG. All rights reserved."
__author__ = "Daniel Klein"

try:
    __license__ = "Apache-2.0"
    __version__ = importlib.metadata.version(__name__)
except importlib.metadata.PackageNotFoundError:
    __version__ = "0.0.0-dev"

__project__ = "aas-server-manager"
__package__ = "aas-server-manager"

check_for_update()

__all__ = ["ServerManager"]
