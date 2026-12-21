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

"""Module to handle connections to AAS repo and registry servers."""

import logging

from tractusx_sdk.aas_manager.aas_http_client import AASConnectionError, AasHttpClient, SdkWrapper, sdk_wrapper
from tractusx_sdk.aas_manager.aas_standard_parser import descriptor_json_helper

from tractusx_sdk.aas_server_manager.models.database_models import (
    AasClientConfiguration,
    create_aas_client_configuration,
)
from tractusx_sdk.aas_server_manager.utilities.constants import StatusCode

_logger = logging.getLogger(__name__)


class ServerManager:
    """Class to manage clients for connections to AAS servers and the AAS registry."""

    __shell_registry_client: AasHttpClient
    __sm_registry_client: AasHttpClient
    __repo_server_wrappers: dict[str, SdkWrapper]
    __primary_repo_wrapper: SdkWrapper | None

    def __init__(self):
        """Initialize ServerManager with default values."""
        self.__shell_registry_client = None
        self.__sm_registry_client = None
        self.__repo_server_wrappers = {}
        self.__primary_repo_wrapper = None

    def is_initialized(self) -> bool:
        """Check if the server manager is initialized.

        :return: True if the server manager is initialized, False otherwise.
        """
        shell_initialized = self.__shell_registry_client is not None

        if not shell_initialized:
            _logger.warning("Shell registry client is not initialized.")

        sm_initialized = self.__sm_registry_client is not None
        if not sm_initialized:
            _logger.warning("Submodel registry client is not initialized.")

        repo_initialized = len(self.__repo_server_wrappers) > 0
        if not repo_initialized:
            _logger.warning("No AAS server wrappers are initialized.")

        primary_repo_initialized = self.get_primary_repo_wrapper() is not None
        if not primary_repo_initialized:
            _logger.warning("Primary AAS server wrapper is not initialized.")

        return shell_initialized and sm_initialized and repo_initialized and primary_repo_initialized

    def get_all_repo_wrappers(self) -> list[SdkWrapper]:
        """Get all AAS server wrappers.

        :return: List of all AAS server wrappers
        """
        return list(self.__repo_server_wrappers.values())

    def get_primary_repo_wrapper(self) -> SdkWrapper | None:
        """Get the primary AAS server wrapper.

        :return: The primary AAS server wrapper or None
        """
        if self.__primary_repo_wrapper is not None:
            return self.__primary_repo_wrapper

        if len(self.__repo_server_wrappers) == 0:
            _logger.debug("No AAS server wrappers available.")
            return None

        # Assuming the first wrapper in the dictionary is the primary one
        first_wrapper = next(wrapper for wrapper in self.__repo_server_wrappers.values())
        self.__primary_repo_wrapper = first_wrapper
        _logger.debug(f"Setting the first AAS server wrapper with base URL '{self.__primary_repo_wrapper.base_url}' as primary.")
        return self.__primary_repo_wrapper

    def set_primary_repo_wrapper(self, base_url: str) -> bool:
        """Set the primary AAS server wrapper.

        :param base_url: The base URL of the primary AAS server
        :return: True if the primary AAS server wrapper was set, False otherwise
        """
        if base_url not in self.__repo_server_wrappers:
            _logger.warning(f"AAS server wrapper for base URL '{base_url}' not found. Cannot set as primary.")
            return False

        wrapper = self.__repo_server_wrappers[base_url]
        self.__primary_repo_wrapper = wrapper
        _logger.debug(f"Setting AAS server wrapper for base URL '{base_url}' as primary.")
        return True

    def set_aas_registry_client(self, client: AasHttpClient) -> None:
        """Set the AAS registry client.

        :param client: The AAS registry client
        """
        self.__shell_registry_client = client

    def get_aas_registry_client(self) -> AasHttpClient:
        """Get the AAS registry client.

        :return: The AAS registry client
        """
        return self.__shell_registry_client

    def set_sm_registry_client(self, client: AasHttpClient) -> None:
        """Set the SM registry client.

        :param client: The SM registry client
        """
        self.__sm_registry_client = client

    def get_sm_registry_client(self) -> AasHttpClient:
        """Get the SM registry client.

        :return: The SM registry client
        """
        return self.__sm_registry_client

    def add_repository_wrapper(self, wrapper: SdkWrapper, *, primary: bool = False) -> None:
        """Add a repository wrapper to the manager.

        :param wrapper: The repository wrapper to add
        :param primary: Whether the wrapper is the primary wrapper
        """
        if wrapper is None or wrapper.base_url is None:
            _logger.error("Cannot add a repository wrapper with no base URL.")
            return

        if wrapper.base_url in self.__repo_server_wrappers:
            _logger.warning(f"Repository server wrapper for base URL '{wrapper.base_url}' already exists. Overwriting.")
            return

        if primary:
            self.__primary_repo_wrapper = wrapper
            _logger.debug(f"Setting repository server wrapper for base URL '{wrapper.base_url}' as primary.")

        _logger.debug(f"Adding repository server wrapper for base URL '{wrapper.base_url}'.")

        self.__repo_server_wrappers[wrapper.base_url] = wrapper

    def remove_repository_wrapper(self, base_url: str) -> None:
        """Remove a repository wrapper from the manager.

        :param base_url: The base URL of the repository wrapper to remove
        """
        if base_url in self.__repo_server_wrappers:
            _logger.debug(f"Removing repository server wrapper for base URL '{base_url}'.")
            del self.__repo_server_wrappers[base_url]

            if self.__primary_repo_wrapper is not None and self.__primary_repo_wrapper.base_url == base_url:
                _logger.debug(f"Removed primary repository server wrapper for base URL '{base_url}'. Resetting primary wrapper.")
                self.__primary_repo_wrapper = None
        else:
            _logger.warning(f"Repository server wrapper for base URL '{base_url}' does not exist. Cannot remove.")

    def get_or_create_repository_wrapper(self, base_url: str) -> SdkWrapper:
        """Get or create an AAS server wrapper for the given base URL.

        :param base_url: The base URL of the AAS server
        :return: The AAS server wrapper or None
        """
        base_url = base_url.removesuffix("/")

        _logger.debug(f"Normalized base URL: '{base_url}'.")
        for key in list(self.__repo_server_wrappers.keys()):
            _logger.debug(f"Existing AAS server wrapper key: '{key}'.")

        if base_url in self.__repo_server_wrappers:
            _logger.debug(f"AAS server wrapper for base URL '{base_url}' found in cache.")
            return self.__repo_server_wrappers[base_url]

        _logger.info(f"AAS server wrapper for base URL '{base_url}' not found in cache. Create new wrapper.")

        client_configuration = create_aas_client_configuration(base_url=base_url)
        try:
            wrapper = connect_to_aas_server(client_configuration)

            if wrapper is None:
                _logger.error(f"Failed to connect to AAS server at base URL '{base_url}'.")
                raise RuntimeError(f"Failed to connect to AAS server at base URL '{base_url}'.")

            _logger.info(f"AAS server wrapper for base URL '{base_url}' created.")
            self.add_repository_wrapper(wrapper)
            return wrapper

        except Exception as e:
            _logger.error(f"Could not create AAS server wrapper for base URL '{base_url}'.")
            raise e

    def get_repo_wrapper_for_shell(self, shell_identifier: str) -> SdkWrapper | None:
        """Get the repository wrapper for a given shell ID.

        :param shell_id: The identifier of the shell.
        :raises HTTPException: If there is an error while fetching the repository wrapper.
        :return: The repository wrapper for the given shell ID.
        """
        if shell_identifier is None:
            raise ValueError("Shell identifier must not be None.")

        _logger.debug(f"Get Asset Administration Shell with ID '{shell_identifier}' from server.")

        descriptor = self.get_aas_registry_client().shell_registry.get_asset_administration_shell_descriptor_by_id(shell_identifier)

        if descriptor is None:
            _logger.warning(f"Shell Descriptor with ID '{shell_identifier}' not found.")
            return None

        href = descriptor_json_helper.get_endpoint_href_by_index(descriptor)

        if href is None:
            _logger.warning(f"No endpoint href found for shell with ID '{shell_identifier}'.")
            return None

        href_data = descriptor_json_helper.parse_endpoint_href(href)

        if href_data is None:
            _logger.warning(f"Failed to parse endpoint href for shell with ID '{shell_identifier}'.")
            return None

        return self.get_or_create_repository_wrapper(href_data.base_url)

    def get_repo_client_for_shell(self, shell_identifier: str) -> AasHttpClient | None:
        """Get the repository client for a given shell ID.

        :param shell_id: The identifier of the shell.
        :raises HTTPException: If there is an error while fetching the repository wrapper.
        :return: The repository client for the given shell ID.
        """
        if shell_identifier is None:
            raise ValueError("Shell identifier must not be None.")

        wrapper = self.get_repo_wrapper_for_shell(shell_identifier)

        if wrapper is None:
            return None

        return wrapper.get_client()

    def get_repo_wrapper_for_submodel(self, submodel_identifier: str) -> SdkWrapper | None:
        """Get the repository wrapper for a given submodel ID.

        :param submodel_id: The identifier of the submodel.
        :raises HTTPException: If there is an error while fetching the repository wrapper.
        :return: The repository wrapper for the given submodel ID.
        """
        if submodel_identifier is None:
            raise ValueError("Submodel identifier must not be None.")

        descriptor = self.__sm_registry_client.submodel_registry.get_submodel_descriptor_by_id(submodel_identifier)

        if descriptor is None:
            _logger.warning(f"Submodel Descriptor with ID '{submodel_identifier}' not found.")
            return None

        href = descriptor_json_helper.get_endpoint_href_by_index(descriptor)

        if href is None:
            _logger.warning(f"No endpoint href found for submodel with ID '{submodel_identifier}'.")
            return None

        href_data = descriptor_json_helper.parse_endpoint_href(href)

        if href_data is None:
            _logger.warning(f"Failed to parse endpoint href for submodel with ID '{submodel_identifier}'.")
            return None

        return self.get_or_create_repository_wrapper(href_data.base_url)

    def get_repo_client_for_submodel(self, submodel_identifier: str) -> AasHttpClient | None:
        """Get the repository client for a given submodel ID.

        :param submodel_id: The identifier of the submodel.
        :raises HTTPException: If there is an error while fetching the repository wrapper.
        :return: The repository client for the given submodel ID.
        """
        if submodel_identifier is None:
            raise ValueError("Submodel identifier must not be None.")

        wrapper = self.get_repo_wrapper_for_submodel(submodel_identifier)

        if wrapper is None:
            return None

        return wrapper.get_client()


def connect_to_aas_server(
    client_configuration: AasClientConfiguration,
    server_secret: str = "",
) -> SdkWrapper | None:
    """Connect to the AAS server and create a server wrapper by a given configuration file.

    :param client_configuration: The AAS client configuration
    :param server_secret: The AAS server authentication secret.
    :param connection_timeout: The connection timeout in seconds.
    :return: The created server wrapper or None
    """
    _logger.debug("Initializing AAS server connection.")

    client_configuration_dict = client_configuration.model_dump()

    # Ensure EncodedIds is set to True for correct handling of IDs, as the AAS server expects encoded IDs in the endpoints
    client_configuration_dict["EncodedIds"] = True

    try:
        wrapper: SdkWrapper | None = sdk_wrapper.create_by_dict(client_configuration_dict, server_secret, server_secret, server_secret)
    except AASConnectionError as e:
        _logger.error(f"Could not create AAS server wrapper: {e}")
        raise

    except Exception as ve:
        _logger.error(f"Could not create AAS server wrapper: {ve}")
        raise AASConnectionError(
            status_code=StatusCode.BAD_GATEWAY.value,
            detail=f"Could not create AAS server wrapper: {ve}",
        ) from ve

    if wrapper is None:
        _logger.error("Could not connect to AAS server. Client not created.")
        raise AASConnectionError(
            status_code=StatusCode.BAD_GATEWAY.value,
            detail="Could not connect to AAS server. Client not created.",
        )

    return wrapper
