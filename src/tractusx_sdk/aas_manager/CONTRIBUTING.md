<!--
#################################################################################
# Copyright (c) 2026 :em engineering methods AG
#
# This work is licensed under the Creative Commons Attribution 4.0
# International License.
# https://creativecommons.org/licenses/by/4.0/
#
# SPDX-License-Identifier: CC-BY-4.0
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
