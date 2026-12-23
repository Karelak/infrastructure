#!/usr/bin/python
from __future__ import annotations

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
        headers={
            "Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]
        },
    )
    return json.load(response)["value"]


def secrets_client(params):
    if not params["client_id"]:
        return oci.secrets.SecretsClient(oci.config.from_file())
    signer = oci.auth.signers.TokenExchangeSigner(
        github_token, params["domain_url"], params["client_id"], params["client_secret"]
    )
    region = params["vault_id"].split(".")[3]
    return oci.secrets.SecretsClient({"region": region}, signer=signer)


def main():
    module = AnsibleModule(
        argument_spec={
            "name": {"required": True},
            "vault_id": {"required": True},
            "domain_url": {
                "fallback": (env_fallback, ["OCI_DOMAIN_URL"]),
            },
            "client_id": {"fallback": (env_fallback, ["OCI_CLIENT_ID"])},
            "client_secret": {
                "no_log": True,
                "fallback": (env_fallback, ["OCI_CLIENT_SECRET"]),
            },
        },
        required_together=[("domain_url", "client_id", "client_secret")],
        supports_check_mode=True,
    )
    if OCI_IMPORT_ERROR:
        module.fail_json(msg=missing_required_lib("oci"), exception=OCI_IMPORT_ERROR)

    try:
        bundle = (
            secrets_client(module.params)
            .get_secret_bundle_by_name(module.params["name"], module.params["vault_id"])
            .data
        )
    except (OSError, oci.exceptions.ClientError, oci.exceptions.ServiceError) as error:
        module.fail_json(
            msg="Could not read the secret: " + to_native(error),
            exception=traceback.format_exc(),
        )

    content = bundle.secret_bundle_content.content
    module.exit_json(changed=False, value=base64.b64decode(content).decode())


if __name__ == "__main__":
    main()
