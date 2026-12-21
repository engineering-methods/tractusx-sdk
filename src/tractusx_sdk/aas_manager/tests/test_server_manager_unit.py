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

from types import SimpleNamespace
from unittest.mock import Mock

from tractusx_sdk.aas_server_manager.classes import server_manager as server_manager_module
from tractusx_sdk.aas_server_manager.classes.server_manager import ServerManager, connect_to_aas_server
from tractusx_sdk.aas_server_manager.models.database_models import create_aas_client_configuration


def _wrapper(base_url: str) -> SimpleNamespace:
    return SimpleNamespace(base_url=base_url)


def test_primary_repository_defaults_to_first_and_resets_after_removal():
    manager = ServerManager()
    first_wrapper = _wrapper("http://first.example")
    second_wrapper = _wrapper("http://second.example")

    manager.add_repository_wrapper(first_wrapper)
    manager.add_repository_wrapper(second_wrapper)

    assert manager.get_primary_repo_wrapper() is first_wrapper

    manager.remove_repository_wrapper(first_wrapper.base_url)

    assert manager.get_primary_repo_wrapper() is second_wrapper


def test_set_primary_repository_returns_false_for_unknown_url():
    manager = ServerManager()

    assert manager.set_primary_repo_wrapper("http://unknown.example") is False


def test_get_or_create_repository_wrapper_reuses_normalized_url(
    monkeypatch,
):
    manager = ServerManager()
    wrapper = _wrapper("http://server.example")
    connect = Mock(return_value=wrapper)
    monkeypatch.setattr(server_manager_module, "connect_to_aas_server", connect)

    assert manager.get_or_create_repository_wrapper("http://server.example/") is wrapper
    assert manager.get_or_create_repository_wrapper("http://server.example") is wrapper

    connect.assert_called_once()


def test_connect_to_aas_server_enables_encoded_ids_and_passes_secret(monkeypatch):
    configuration = create_aas_client_configuration("http://server.example")
    wrapper = object()
    create_wrapper = Mock(return_value=wrapper)
    monkeypatch.setattr(
        server_manager_module.sdk_wrapper, "create_by_dict", create_wrapper
    )

    result = connect_to_aas_server(configuration, server_secret="secret")

    assert result is wrapper
    client_configuration, *secrets = create_wrapper.call_args.args
    assert client_configuration["EncodedIds"] is True
    assert secrets == ["secret", "secret", "secret"]
# Copyright (c) 2026 :em engineering methods AG
# SPDX-License-Identifier: Apache-2.0

