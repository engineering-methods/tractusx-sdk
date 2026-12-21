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

# Contributing

Thank you for your interest in contributing to AAS Server Manager.

## Development setup

1. Use Python 3.13 and Docker with Docker Compose.
2. Open the repository in VS Code with the Dev Containers extension, or follow [INSTALL.md](INSTALL.md).
3. Start the local Eclipse BaSyx services before running integration tests.

## Quality checks

Run all relevant checks before submitting a merge request:

```bash
ruff check .
pytest
```

Keep test fixtures and server configurations free of credentials and environment-specific secrets.

## Submitting changes

1. Create a focused branch for each change.
2. Add or update pytest coverage for behavioral changes.
3. Update the README or INSTALL documentation when user-facing behavior changes.
4. Use clear commit and merge-request descriptions that explain the problem, implementation, and validation.

## Reporting issues

Use the [GitLab issue tracker](https://gitlab.alm.em.ag/em/confinity_x_apps/engineering_app/tractus_x_open_source/-/issues) for bugs and feature requests. Include reproduction steps, expected behavior, actual behavior, Python and Docker versions, and relevant sanitized logs.
