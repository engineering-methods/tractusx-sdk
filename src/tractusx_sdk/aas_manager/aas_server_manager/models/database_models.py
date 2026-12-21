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

from tractusx_sdk.aas_manager.aas_http_client.classes.Configuration.config_classes import AuthenticationConfig
from pydantic import BaseModel, Field


class AasClientConfiguration(BaseModel):
    """Represents the configuration for connecting to an AAS client."""

    base_url: str
    https_proxy: str | None = Field(default=None)
    http_proxy: str | None = Field(default=None)
    ssl_verify: bool = Field(default=True)
    trust_env: bool = Field(default=True)
    auth_settings: AuthenticationConfig = Field(default_factory=AuthenticationConfig)


def create_aas_client_configuration(
    base_url: str,
    https_proxy: str | None = None,
    http_proxy: str | None = None,
    ssl_verify: bool = True,
    trust_env: bool = True,
    auth_settings: AuthenticationConfig | None = None,
) -> AasClientConfiguration:
    """Create a new AAS client configuration."""
    if auth_settings is None:
        auth_settings = AuthenticationConfig()

    return AasClientConfiguration(
        base_url=base_url,
        https_proxy=https_proxy,
        http_proxy=http_proxy,
        ssl_verify=ssl_verify,
        trust_env=trust_env,
        auth_settings=auth_settings,
    )
