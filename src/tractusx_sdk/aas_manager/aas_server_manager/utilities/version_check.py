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

"""Utility functions for version checking."""

import importlib.metadata
import logging

import requests

_logger = logging.getLogger(__name__)


def check_for_update(package_name="aas-server-manager"):
    """Check for updates of the package on PyPI.

    :param package_name: The name of the package to check for updates, defaults to "aas-server-manager"
    """
    try:
        current_version = importlib.metadata.version(package_name)
        pypi_url = f"https://pypi.org/pypi/{package_name}/json"
        latest_version = requests.get(pypi_url, timeout=3).json()["info"]["version"]

        if current_version != latest_version:
            _logger.warning(
                f"⚠️  A new version for package '{package_name}' is available: "
                f"{latest_version} (currently installed: {current_version}). "
                f"Use the following command to update the package: pip install --upgrade {package_name}"
            )
    except Exception as exc:
        _logger.exception(f"Exception occurred while checking for package update: {exc}")
