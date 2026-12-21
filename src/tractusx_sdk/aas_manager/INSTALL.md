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

# Installation

This guide describes how to install AAS Server Manager for local development and testing.

## Prerequisites

Before installing, ensure that you have:

* Python 3.13
* `pip` and `venv`
* Docker with Docker Compose for the local Eclipse BaSyx test environment
* Visual Studio Code with the Dev Containers extension for the recommended development setup
* Network access to PyPI and the container registries

## Install from a local checkout

1. Clone the repository and enter the repository directory:

   

```bash
   git clone https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source.git
   cd tractus_x_open_source
   ```

2. Create and activate a virtual environment:

   

```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   ```

3. Upgrade `pip` and install the dependencies:

   

```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. Add the repository root to `PYTHONPATH`:

   

```bash
   export PYTHONPATH="$PWD"
   ```

Keep the virtual environment activated in every terminal where you use the package.

## Recommended VS Code setup

The repository provides a development container with Python 3.13 and Eclipse BaSyx test services.

1. Open the repository in VS Code.
2. Run **Dev Containers: Reopen in Container**.
3. Wait for the container setup to complete. VS Code installs `requirements.txt` automatically.

## Start the local test environment

To start PostgreSQL and both Eclipse BaSyx AAS environments without opening the dev container:

```bash
docker compose -f .devcontainer/docker-compose.yaml up -d
```

The services use these addresses:

| Service | Host address |
| --- | --- |
| Primary AAS environment | `http://localhost:8084` |
| Slave AAS environment | `http://localhost:8085` |

Inside the Docker network, the services are available as `aas_environment_asm:8084` and `aas_environment_slave_asm:8085` .

## Kubernetes and Helm

AAS Server Manager is a Python library and does not currently provide a Helm chart.

For Kubernetes deployments that use Eclipse Tractus-X components, use charts from the official [Eclipse Tractus-X Helm chart repository](https://github.com/eclipse-tractusx/charts). Review the chart-specific `README.md` for prerequisites, configuration, upgrades, and uninstallation before deployment.

Do not substitute third-party or unreviewed chart sources for the official Eclipse Tractus-X chart repository.

## Verify the installation

1. Verify the Python environment:

   

```bash
   python --version
   python -c "from aas_server_manager import ServerManager; print(ServerManager.__name__)"
   ```

2. Verify that the Docker services are running:

   

```bash
   docker compose -f .devcontainer/docker-compose.yaml ps
   ```

3. Verify both AAS environment endpoints:

   

```bash
   curl --fail --show-error http://localhost:8084/
   curl --fail --show-error http://localhost:8085/
   ```

4. Run the test suite:

   

```bash
   pytest
   ```

For integration tests, the Eclipse BaSyx services must remain running.

## Upgrade

Update the local checkout and Python dependencies:

```bash
git pull --ff-only
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install --upgrade -r requirements.txt
```

Upgrade the Docker test services and recreate containers when configuration or images have changed:

```bash
docker compose -f .devcontainer/docker-compose.yaml pull
docker compose -f .devcontainer/docker-compose.yaml up -d --force-recreate
```

## Uninstall

Stop and remove the local test containers:

```bash
docker compose -f .devcontainer/docker-compose.yaml down
```

To remove PostgreSQL data as well:

```bash
docker compose -f .devcontainer/docker-compose.yaml down --volumes
```

Deactivate and remove the Python virtual environment:

```bash
deactivate
rm -rf .venv
```

`rm -rf .venv` removes only the repository-local virtual environment.

## Troubleshooting and FAQ

### A service is not reachable on port 8084 or 8085

Check the container status and logs:

```bash
docker compose -f .devcontainer/docker-compose.yaml ps
docker compose -f .devcontainer/docker-compose.yaml logs
```

Confirm that no other process is already using ports `8084` , `8085` , or `5432` .

### PostgreSQL reports that it is not ready

Wait for the health check to pass, then restart dependent services:

```bash
docker compose -f .devcontainer/docker-compose.yaml up -d --wait
```

If the database remains unhealthy, inspect PostgreSQL logs:

```bash
docker compose -f .devcontainer/docker-compose.yaml logs postgres
```

### Tests cannot connect to Eclipse BaSyx

* Start the Docker Compose services before running `pytest`.
* Use `aas_environment_asm:8084` and `aas_environment_slave_asm:8085` when tests run inside the dev container.
* Use `localhost:8084` and `localhost:8085` from the host machine.
* Review `tests/server_configs/*.json` for endpoint and proxy settings.

### `python` or `pytest` uses the wrong environment

Deactivate any existing environment and activate the repository virtual environment:

```bash
deactivate 2>/dev/null || true
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Additional resources

* [README](README.md)
* [aas-http-client documentation](https://github.com/fluid40/aas-http-client)
* [Eclipse Tractus-X Helm charts](https://github.com/eclipse-tractusx/charts)
* [Eclipse BaSyx documentation](https://eclipse.dev/basyx/)

## Support and feedback

Report installation problems or request improvements through the repository issue tracker or with the maintainers:

* Repository: <https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source>
* Maintained by: `:em engineering methods AG`
