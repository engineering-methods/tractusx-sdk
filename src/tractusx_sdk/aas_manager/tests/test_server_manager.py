import json
from pathlib import Path

import pytest
from aas_http_client import SdkWrapper

from aas_server_manager.classes.server_manager import (
    ServerManager,
    connect_to_aas_server,
)
from aas_server_manager.models import database_models

CONFIG_FILE_REPO = "./tests/server_configs/aas_env.json"
CONFIG_FILE_REPO_SLAVE = "./tests/server_configs/aas_env_slave.json"
CONFIG_FILE_SHELL_REG = "./tests/server_configs/shell_registry.json"
CONFIG_FILE_SM_REG = "./tests/server_configs/sm_registry.json"


@pytest.fixture(scope="module")
def aas_repo_wrapper() -> SdkWrapper:
    try:
        config_file = Path(CONFIG_FILE_REPO)
        config_string = config_file.read_text(encoding="utf-8")
        configuration_dict = json.loads(config_string)

        configuration = database_models.AasClientConfiguration.model_validate(
            configuration_dict
        )
        wrapper = connect_to_aas_server(configuration)
    except Exception as e:
        raise RuntimeError("Unable to connect to server.") from e

    return wrapper


@pytest.fixture(scope="module")
def aas_repo_wrapper_slave() -> SdkWrapper:
    try:
        config_file = Path(CONFIG_FILE_REPO_SLAVE)
        config_string = config_file.read_text(encoding="utf-8")
        configuration_dict = json.loads(config_string)

        configuration = database_models.AasClientConfiguration.model_validate(
            configuration_dict
        )
        wrapper = connect_to_aas_server(configuration)
    except Exception as e:
        raise RuntimeError("Unable to connect to server.") from e

    return wrapper


@pytest.fixture(scope="module")
def sm_registry_wrapper() -> SdkWrapper:
    try:
        config_file = Path(CONFIG_FILE_SM_REG)
        config_string = config_file.read_text(encoding="utf-8")
        configuration_dict = json.loads(config_string)

        configuration = database_models.AasClientConfiguration.model_validate(
            configuration_dict
        )
        wrapper = connect_to_aas_server(configuration)
    except Exception as e:
        raise RuntimeError("Unable to connect to server.") from e

    return wrapper


@pytest.fixture(scope="module")
def shell_registry_wrapper() -> SdkWrapper:
    try:
        config_file = Path(CONFIG_FILE_SHELL_REG)
        config_string = config_file.read_text(encoding="utf-8")
        configuration_dict = json.loads(config_string)

        configuration = database_models.AasClientConfiguration.model_validate(
            configuration_dict
        )
        wrapper = connect_to_aas_server(configuration)
    except Exception as e:
        raise RuntimeError("Unable to connect to server.") from e

    return wrapper


@pytest.fixture(scope="module")
def server_manager() -> ServerManager:
    return ServerManager()


def test_000_connect_to_shell_registry(shell_registry_wrapper: SdkWrapper):
    assert shell_registry_wrapper is not None
    assert shell_registry_wrapper.get_client() is not None
    assert shell_registry_wrapper.base_url == "http://aas_environment_asm:8084"

    result = shell_registry_wrapper.get_client().shell_registry.get_all_asset_administration_shell_descriptors()
    assert result is not None
    assert isinstance(result, dict)
    assert "result" in result
    assert isinstance(result["result"], list)


def test_001_connect_to_sm_registry(sm_registry_wrapper: SdkWrapper):
    assert sm_registry_wrapper is not None
    assert sm_registry_wrapper.get_client() is not None
    assert sm_registry_wrapper.base_url == "http://aas_environment_asm:8084"

    result = sm_registry_wrapper.get_client().submodel_registry.get_all_submodel_descriptors()
    assert result is not None
    assert isinstance(result, dict)
    assert "result" in result
    assert isinstance(result["result"], list)


def test_002_connect_to_aas_env(aas_repo_wrapper: SdkWrapper):
    assert aas_repo_wrapper is not None
    assert aas_repo_wrapper.get_client() is not None
    assert aas_repo_wrapper.base_url == "http://aas_environment_asm:8084"

    result = aas_repo_wrapper.get_all_asset_administration_shells()
    assert result is not None
    assert isinstance(result.result, list)


def test_003_server_manager_initialization(
    aas_repo_wrapper: SdkWrapper,
    sm_registry_wrapper: SdkWrapper,
    shell_registry_wrapper: SdkWrapper,
    server_manager: ServerManager,
):
    server_manager = ServerManager()
    server_manager.add_repository_wrapper(aas_repo_wrapper)
    server_manager.set_aas_registry_client(shell_registry_wrapper)
    server_manager.set_sm_registry_client(sm_registry_wrapper)

    assert server_manager.get_aas_registry_client() is not None
    assert server_manager.get_sm_registry_client() is not None
    assert server_manager.get_all_repo_wrappers() is not None
    assert isinstance(server_manager.get_all_repo_wrappers(), list)
    assert len(server_manager.get_all_repo_wrappers()) == 1


def test_004_add_additional_repo_wrapper_same_url(
    aas_repo_wrapper: SdkWrapper,
    server_manager: ServerManager,
):
    server_manager.add_repository_wrapper(aas_repo_wrapper)

    assert server_manager.get_all_repo_wrappers() is not None
    assert isinstance(server_manager.get_all_repo_wrappers(), list)
    assert len(server_manager.get_all_repo_wrappers()) == 1

    # Try to add the same repository wrapper again (same base URL)
    server_manager.add_repository_wrapper(aas_repo_wrapper)
    assert len(server_manager.get_all_repo_wrappers()) == 1


def test_005_add_additional_repo_wrapper(
    aas_repo_wrapper_slave: SdkWrapper,
    server_manager: ServerManager,
):
    assert server_manager.get_all_repo_wrappers() is not None
    assert isinstance(server_manager.get_all_repo_wrappers(), list)
    assert len(server_manager.get_all_repo_wrappers()) == 1

    # Try to add the same repository wrapper again (same base URL)
    server_manager.add_repository_wrapper(aas_repo_wrapper_slave)
    assert len(server_manager.get_all_repo_wrappers()) == 2
