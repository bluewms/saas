#!/usr/bin/env bash
# Transfer committed code through SSH when the server cannot reach GitHub.
set -euo pipefail
umask 077
usage() {
    echo 'Usage: sync-cloud-code.sh saas|bluewms [REF] [--activate]' >&2
    echo 'Set SAAS_CLOUD_SSH_CONFIG (optional), SAAS_CLOUD_HOST (default cloud-ali-blue).' >&2
    exit 2
}
[[ $# -ge 1 && $# -le 3 ]] || usage
project=$1; shift
case "$project" in saas|bluewms) ;; *) usage ;; esac
revision_ref=HEAD
if [[ $# -gt 0 && $1 != --activate ]]; then revision_ref=$1; shift; fi
activate=0
if [[ $# -gt 0 && $1 == --activate ]]; then activate=1; shift; fi
[[ $# == 0 ]] || usage
script_dir=$(cd "$(dirname "$0")" && pwd)
saas_checkout=$(cd "$script_dir/../.." && pwd)
source_checkout=$saas_checkout
if [[ $project == bluewms ]]; then
    source_checkout=${SAAS_BLUEWMS_SOURCE:-$(dirname "$saas_checkout")/bluewms}
fi
[[ -z $(git -C "$source_checkout" status --porcelain) ]] || {
    echo 'Source checkout has local changes. Commit or preserve them before syncing.' >&2; exit 1;
}
revision=$(git -C "$source_checkout" rev-parse --verify "$revision_ref^{commit}")
host=${SAAS_CLOUD_HOST:-cloud-ali-blue}
ssh_options=(-o BatchMode=yes -o ConnectTimeout=15)
if [[ -n ${SAAS_CLOUD_SSH_CONFIG:-} ]]; then ssh_options+=(-F "$SAAS_CLOUD_SSH_CONFIG"); fi
temporary=$(mktemp -d)
bundle_ref=refs/code-sync/$revision
created_ref=0
cleanup() {
    if [[ $created_ref == 1 ]]; then git -C "$source_checkout" update-ref -d "$bundle_ref" "$revision"; fi
    rm -rf -- "$temporary"
}
trap cleanup EXIT
# Do not overwrite a pre-existing local reference.
if ! git -C "$source_checkout" show-ref --verify --quiet "$bundle_ref"; then
    git -C "$source_checkout" update-ref "$bundle_ref" "$revision" ''
    created_ref=1
fi
[[ $(git -C "$source_checkout" rev-parse "$bundle_ref") == "$revision" ]]
git -C "$source_checkout" bundle create "$temporary/source.bundle" "$bundle_ref"
root=/srv/bluewms-saas
ssh "${ssh_options[@]}" "$host" "umask 077; mkdir -p $root/code-sync"
incoming=$(ssh "${ssh_options[@]}" "$host" "mktemp $root/code-sync/incoming.XXXXXXXX.bundle")
[[ $incoming =~ ^/srv/bluewms-saas/code-sync/incoming\.[a-zA-Z0-9]+\.bundle$ ]]
scp "${ssh_options[@]}" "$script_dir/cloud/code-release.sh" "$host:$root/code-sync/code-release.sh"
scp "${ssh_options[@]}" "$temporary/source.bundle" "$host:$incoming"
ssh "${ssh_options[@]}" "$host" "bash $root/code-sync/code-release.sh import $project $revision $incoming"
if [[ $activate == 1 ]]; then
    ssh "${ssh_options[@]}" "$host" "bash $root/code-sync/code-release.sh activate $project $revision"
fi
