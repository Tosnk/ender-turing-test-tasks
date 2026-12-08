#!/usr/bin/env bash
# Deletes everything deploy.sh created, including the blog's data.
# Terraform lists what will be destroyed and asks for confirmation.
set -euo pipefail
# shellcheck source=lib.sh
. "$(dirname "$0")/lib.sh"

tf init -input=false
tf destroy
