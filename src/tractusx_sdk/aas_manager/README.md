<!--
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
-->

# AAS Server Manager

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](INSTALL.md)
[![Pipeline status](https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source/badges/main/pipeline.svg)](https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source/-/pipelines)

## Summary

The `aas-server-manager` project provides a Python library for managing connections to Asset Administration Shell (AAS) repositories and registries in the Tractus-X ecosystem.

It centralizes shell and submodel registry clients, manages multiple AAS repository wrappers, and supports selecting a primary repository. The library uses Pydantic-based client configurations and the `aas-http-client` and `aas-standard-parser` packages for authenticated connections, endpoint discovery, and descriptor parsing.

The repository includes pytest coverage for repository and registry connections, server-manager initialization, wrapper management, and primary-repository selection.

## Features

* Manage Asset Administration Shell and submodel registry clients.
* Connect to and cache multiple AAS repository servers.
* Automatically resolve repository endpoints from shell and submodel descriptors.
* Select, read, add, and remove primary or additional repository wrappers.
* Configure HTTPS/HTTP proxies, SSL verification, environment trust, and authentication.
* Validate and normalize AAS client configurations with Pydantic.
* Report connection and initialization issues through Python logging.
* Check whether a newer `aas-server-manager` package is available on PyPI.

## Requirements

* Python 3.13
* Docker with Docker Compose
* Visual Studio Code with the Dev Containers extension for the recommended setup

Runtime dependencies are defined in `requirements.txt` :

* `aas-http-client==1.4.4`
* `aas-standard-parser==0.8.9`

## Development setup

The repository includes a VS Code dev container with Python 3.13 and the Eclipse BaSyx test environment.

1. Open the repository in VS Code.
2. Run **Dev Containers: Reopen in Container**.
3. Wait for the container and dependencies to start.

The dev container automatically installs the Python requirements. It starts PostgreSQL and one primary and one slave AAS environment:

| Service | Address |
| --- | --- |
| Primary AAS environment | `http://aas_environment_asm:8084` |
| Slave AAS environment | `http://aas_environment_slave_asm:8085` |
| PostgreSQL | `postgres:5432` |

The primary and slave environments are also published on host ports `8084` and `8085` .

To run the services with Docker without opening the dev container, use:

```bash
docker compose -f .devcontainer/docker-compose.yaml up -d
```

## Installation

See [INSTALL.md](INSTALL.md) for prerequisites, copy-paste installation commands, local test services, verification, upgrade, uninstallation, troubleshooting, and support information.

## Usage

### Create a server manager

```python
from aas_server_manager import ServerManager

manager = ServerManager()
```

### Connect registry and repository clients

```python
from aas_server_manager.classes.server_manager import connect_to_aas_server
from aas_server_manager.models.database_models import create_aas_client_configuration

repository_config = create_aas_client_configuration(
    base_url="http://aas_environment_asm:8084",
)
repository_wrapper = connect_to_aas_server(repository_config)

registry_config = create_aas_client_configuration(
    base_url="http://aas_environment_asm:8084",
)
registry_wrapper = connect_to_aas_server(registry_config)

manager.add_repository_wrapper(repository_wrapper, primary=True)
manager.set_aas_registry_client(registry_wrapper.get_client())
manager.set_sm_registry_client(registry_wrapper.get_client())
```

Registry access remains available through the configured HTTP client:

```python
shell_registry = manager.get_aas_registry_client().shell_registry
submodel_registry = manager.get_sm_registry_client().submodel_registry

shell_descriptors = shell_registry.get_all_asset_administration_shell_descriptors()
submodel_descriptors = submodel_registry.get_all_submodel_descriptors()
```

### Select repository servers

```python
manager.set_primary_repo_wrapper("http://aas_environment_asm:8084")

primary = manager.get_primary_repo_wrapper()
repositories = manager.get_all_repo_wrappers()

manager.remove_repository_wrapper("http://aas_environment_asm:8084")
```

### Resolve a repository from a registry descriptor

Given an AAS shell or submodel identifier, the manager can read the relevant registry descriptor and create or reuse the repository wrapper from its endpoint:

```python
repository_wrapper = manager.get_repo_wrapper_for_shell("shell-id")
repository_client = manager.get_repo_client_for_shell("shell-id")

submodel_wrapper = manager.get_repo_wrapper_for_submodel("submodel-id")
submodel_client = manager.get_repo_client_for_submodel("submodel-id")
```

Use `is_initialized()` to verify that both registries and at least one repository are configured:

```python
if not manager.is_initialized():
    raise RuntimeError("AAS server manager is not fully initialized")
```

## Configuration

For details on configuring AAS server connections, see the [aas-http-client documentation](https://github.com/fluid40/aas-http-client).

`AasClientConfiguration` supports the following settings:

| Field | Description | Default |
| --- | --- | --- |
| `base_url` | AAS server base URL | Required |
| `https_proxy` | HTTPS proxy URL | `None` |
| `http_proxy` | HTTP proxy URL | `None` |
| `ssl_verify` | Verify TLS certificates | `True` |
| `trust_env` | Allow trust of environment proxy settings | `True` |
| `auth_settings` | Authentication configuration | `AuthenticationConfig()` |

Repository URLs are normalized by removing a trailing slash before they are used as cache keys.

## Tests

The test suite uses live Eclipse BaSyx services. Start the dev-container services before running it.

```bash
pytest
```

Run a focused test file with:

```bash
pytest tests/test_server_manager.py
```

The tests cover registry connectivity, AAS repository connectivity, manager initialization, duplicate repository handling, and multiple repository wrappers.

## Project structure

```text
aas_server_manager/
  classes/
    server_manager.py       # ServerManager and connection helpers
  models/
    database_models.py      # AAS client configuration models
  utilities/
    constants.py            # HTTP status constants
    version_check.py        # PyPI update notification
tests/
  test_server_manager.py    # Integration tests
  server_configs/           # AAS environment and registry configurations
.devcontainer/
  docker-compose.yaml       # Development and test infrastructure
  devcontainer.json         # VS Code dev-container setup
  Dockerfile
requirements.txt
ruff.toml
```

## Development

The repository uses Ruff for Python linting. Run it against the source tree with:

```bash
ruff check .
```

Keep integration test server configurations out of version control if they contain credentials or environment-specific values.

## Troubleshooting and FAQ

* **A test or service cannot connect to a local AAS environment:** Start the Docker Compose services and verify port `8084` or `8085` is not occupied.
* **The container status is unhealthy:** Inspect logs with `docker compose -f .devcontainer/docker-compose.yaml logs`.
* **Python imports fail:** Confirm you activated `.venv` and set `PYTHONPATH="$PWD"` as described in [INSTALL.md](INSTALL.md).
* **The tests use an incorrect endpoint:** From the host use `localhost:8084` or `localhost:8085`; inside the dev container use `aas_environment_asm:8084` or `aas_environment_slave_asm:8085`.

See [INSTALL.md](INSTALL.md#troubleshooting-and-faq) for the complete troubleshooting guide.

## Contributing

Contributions are welcome. Before opening a merge request, read the [contribution guidelines](CONTRIBUTING.md) for the development workflow, quality checks, and pull-request expectations.

## Contact

* Report bugs or request features in the [GitLab issue tracker](https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source/-/issues).
* For installation or integration questions, contact the maintainers of `:em engineering methods AG`.

## License

This project is licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for notable releases and changes.

## Authors

Maintained by :em engineering methods AG.
