#!/bin/bash
#
# setup.sh - Download and build adaptagrams dependency
#
set -e  # Exit on error

CWD="$(pwd)"
NAME="adaptagrams"
THIRDPARTY="${CWD}/thirdparty"
PREFIX="${THIRDPARTY}/${NAME}"
PATCHES="${CWD}/scripts/patches"
COMMIT="$(cat "${CWD}/scripts/adaptagrams.commit")"

# Apply every patch in scripts/patches to the freshly cloned source tree.
# Patches are skipped if already applied, so re-running setup on an existing
# clone is safe. Must be called from the root of the adaptagrams checkout.
apply_patches() {
    [ -d "${PATCHES}" ] || return 0
    for patch in "${PATCHES}"/*.patch; do
        [ -e "${patch}" ] || continue
        if git apply --reverse --check "${patch}" 2>/dev/null; then
            echo "Already applied: $(basename "${patch}")"
        else
            echo "Applying: $(basename "${patch}")"
            git apply "${patch}"
        fi
    done
}

get_adaptagrams() {
    echo "Fetching ${NAME} from fork..."
    mkdir -p build "${THIRDPARTY}"
    cd build
    if [ ! -d "${NAME}" ]; then
        git init -q "${NAME}"
        git -C "${NAME}" fetch -q --depth 1 \
            https://github.com/shakfu/adaptagrams.git "${COMMIT}"
        git -C "${NAME}" checkout -q --detach FETCH_HEAD
    fi
    cd "${NAME}"
    apply_patches
    # Optimised, with assertions on. Matches CMakeLists.txt.
    CXXFLAGS="-O3 ${CXXFLAGS}" make install
    mv build/install "${PREFIX}"
}

remove_current() {
    echo "Removing existing build artifacts..."
    rm -rf build thirdparty
}

main() {
    remove_current
    get_adaptagrams
    echo "Done. Adaptagrams installed to ${PREFIX}"
}

main
