#!/usr/bin/env bash
# Server-side helper for the existing /srv/bluewms-saas deployment.
set -euo pipefail
umask 077
root=/srv/bluewms-saas
usage() {
    echo 'Usage: code-release.sh import|activate saas|bluewms COMMIT [BUNDLE]' >&2
    exit 2
}
[[ $# -ge 3 ]] || usage
action=$1 project=$2 revision=$3
[[ $revision =~ ^[0-9a-f]{40}$ ]] || usage
case "$project" in
    saas) checkout=$root/repo; services=(master client) ;;
    bluewms) checkout=$root/bluewms; services=(client) ;;
    *) usage ;;
esac
mkdir -p "$root/code-sync"
exec 9>"$root/code-sync/release.lock"
flock -n 9 || { echo 'Another code release is running.' >&2; exit 1; }

case "$action" in
    import)
        [[ $# == 4 && -f $4 ]] || usage
        bundle=$(realpath "$4")
        [[ $bundle == "$root"/code-sync/incoming.*.bundle ]] || usage
        if [[ ! -e $checkout ]]; then
            (umask 022; git init -q "$checkout")
            git -C "$checkout" remote add origin "https://github.com/bluewms/$project.git"
        fi
        git -C "$checkout" rev-parse --git-dir >/dev/null
        git -C "$checkout" bundle verify "$bundle"
        git -C "$checkout" fetch "$bundle" "refs/code-sync/$revision:refs/code-sync/$revision"
        [[ $(git -C "$checkout" rev-parse "refs/code-sync/$revision^{commit}") == "$revision" ]]
        # The first import prepares a new checkout; existing releases stay pinned.
        if ! git -C "$checkout" rev-parse --verify HEAD >/dev/null 2>&1; then
            (umask 022; git -C "$checkout" checkout --detach "$revision")
        fi
        rm -- "$bundle"
        printf 'STAGED %s %s; active=%s\n' "$project" "$revision" "$(git -C "$checkout" rev-parse HEAD)"
        ;;
    activate)
        [[ $# == 3 ]] || usage
        [[ -z $(git -C "$checkout" status --porcelain) ]] || {
            echo 'Checkout has local changes. Preserve them before activation.' >&2; exit 1;
        }
        [[ $(git -C "$checkout" rev-parse "refs/code-sync/$revision^{commit}") == "$revision" ]]
        previous=$(git -C "$checkout" rev-parse HEAD)
        if [[ $previous == "$revision" ]]; then
            echo "Already active: $project $revision"; exit 0
        fi
        cd "$root/repo/saas-addons"
        # shellcheck disable=SC1091
        source "$root/staging.sh"
        staging_compose config --quiet
        record="$root/code-sync/$(date -u +%Y%m%dT%H%M%S)-$project-$revision.log"
        printf 'previous=%s\nrequested=%s\n' "$previous" "$revision" > "$record"
        staging_compose stop "${services[@]}"
        (umask 022; git -C "$checkout" checkout --detach "$revision")
        # No database migration or module installation is implied by activation.
        if staging_compose up -d --no-deps --wait --wait-timeout 150 "${services[@]}"; then
            echo 'status=healthy' >> "$record"
            echo "ACTIVE $project $revision; previous=$previous"
        else
            echo 'status=health-check-failed' >> "$record"
            echo "Activation failed. Inspect services and $record; no automatic rollback was attempted." >&2
            exit 1
        fi
        ;;
    *) usage ;;
esac
