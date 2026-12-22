#!/usr/bin/python
from __future__ import annotations

DOCUMENTATION = r"""
---
module: oci_secret_info
short_description: Read a secret from OCI Vault
description:
  - Reads the current version of a secret from OCI Vault.
  - Logs in with a GitHub Actions OIDC token when O(client_id) is set, and with C(~/.oci/config) otherwise.
author:
  - Kaarel Part (@Karelak)
requirements:
  - oci
options:
  secret_id:
    description: OCID of the secret.
    type: str
    required: true
  domain_url:
    description:
      - URL of the OCI identity domain.
      - Defaults to the E(OCI_DOMAIN_URL) environment variable.
    type: str
  client_id:
    description:
      - Client ID of the OCI app that exchanges the token.
      - Defaults to the E(OCI_CLIENT_ID) environment variable.
    type: str
  client_secret:
    description:
      - Client secret of the OCI app that exchanges the token.
      - Defaults to the E(OCI_CLIENT_SECRET) environment variable.
    type: str
attributes:
  check_mode:
    description: Can run in check mode without making changes.
    support: full
"""

EXAMPLES = r"""
- name: Read a secret
  karelak.infrastructure.oci_secret_info:
    secret_id: ocid1.vaultsecret.oc1.uk-london-1.example
  delegate_to: localhost
  register: result
  no_log: true
"""

RETURN = r"""
value:
  description: Decoded content of the secret.
  returned: success
  type: str
"""

import base64
import json
import os
import traceback

from ansible.module_utils.basic import AnsibleModule, env_fallback, missing_required_lib
from ansible.module_utils.common.text.converters import to_native
from ansible.module_utils.urls import open_url

try:
    import oci

    OCI_IMPORT_ERROR = None
except ImportError:
    OCI_IMPORT_ERROR = traceback.format_exc()


def github_token():
    response = open_url(
        os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=oci",
        headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]},
    )
    return json.load(response)["value"]


def secrets_client(params):
    if not params["client_id"]:
        return oci.secrets.SecretsClient(oci.config.from_file())
    signer = oci.auth.signers.TokenExchangeSigner(
        github_token, params["domain_url"], params["client_id"], params["client_secret"]
    )
    region = params["secret_id"].split(".")[3]
    return oci.secrets.SecretsClient({"region": region}, signer=signer)


def main():
    module = AnsibleModule(
        argument_spec=dict(
            secret_id=dict(type="str", required=True),
            domain_url=dict(type="str", fallback=(env_fallback, ["OCI_DOMAIN_URL"])),
            client_id=dict(type="str", fallback=(env_fallback, ["OCI_CLIENT_ID"])),
            client_secret=dict(type="str", no_log=True, fallback=(env_fallback, ["OCI_CLIENT_SECRET"])),
        ),
        required_together=[("domain_url", "client_id", "client_secret")],
        supports_check_mode=True,
    )
    if OCI_IMPORT_ERROR:
        module.fail_json(msg=missing_required_lib("oci"), exception=OCI_IMPORT_ERROR)

    try:
        bundle = secrets_client(module.params).get_secret_bundle(module.params["secret_id"]).data
    except Exception as error:
        module.fail_json(msg="Could not read the secret: " + to_native(error), exception=traceback.format_exc())

    content = bundle.secret_bundle_content.content
    module.exit_json(changed=False, value=base64.b64decode(content).decode())


if __name__ == "__main__":
    main()
