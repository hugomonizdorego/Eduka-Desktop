#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Build Merkadu, Gallery, Photo, Xanara and Taca, the applications of SDE
# (the Selviana Desktop Environment), as Debian 13 "trixie" packages for
# Edukasaun OS. The source is SDE at the commit of packaging/sde-apps/SOURCE
# with the patches of packaging/sde-apps/patches; the packages land in
# dist/. Run it as root on Debian 13, or with --chroot DIR in a Debian 13
# chroot (packaging/sde-apps/README.md). Options: --chroot DIR, --jobs N.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CHROOT=
JOBS=$(nproc 2>/dev/null || echo 2)
while [ $# -gt 0 ]; do
    case "$1" in
        --chroot) CHROOT=${2:?--chroot needs a folder}; shift 2 ;;
        --jobs) JOBS=${2:?--jobs needs a number}; shift 2 ;;
        -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
        *) echo "build-sde-apps: unknown option: $1" >&2; exit 2 ;;
    esac
done
case "$JOBS" in ''|*[!0-9]*) echo "build-sde-apps: --jobs needs a number" >&2; exit 2 ;; esac
if [ "$(id -u)" != 0 ]; then
    echo "build-sde-apps: run as root (it installs the build dependencies)" >&2; exit 1
fi

URL='' COMMIT=''
. "$ROOT/packaging/sde-apps/SOURCE"
APPS="merkadu sde-gallery sde-photo xanara taca"

if [ -n "$CHROOT" ]; then
    CHROOT=$(cd "$CHROOT" && pwd)
    [ -f "$CHROOT/etc/debian_version" ] || { echo "build-sde-apps: $CHROOT is not a Debian chroot" >&2; exit 1; }
    WORK=$CHROOT/build/sde-apps
    INSIDE=/build/sde-apps
else
    WORK=$ROOT/build/sde-apps
    INSIDE=$WORK
fi
release=$( (cat "${CHROOT}/etc/debian_version") 2>/dev/null || echo unknown)
case "$release" in
    13*|trixie*) ;;
    *) echo "build-sde-apps: warning: this is Debian $release, not Debian 13; the packages will need its libraries" >&2 ;;
esac

# A fresh copy of the source at the pinned commit, with the patches.
case "$WORK" in
    /*/build/sde-apps) rm -rf -- "$WORK" ;;
    *) echo "build-sde-apps: unexpected work folder $WORK" >&2; exit 1 ;;
esac
mkdir -p "$WORK/src"
git -C "$WORK/src" init -q
git -C "$WORK/src" fetch -q --depth 1 "$URL" "$COMMIT"
git -C "$WORK/src" checkout -q --detach FETCH_HEAD
if [ "$(git -C "$WORK/src" rev-parse HEAD)" != "$COMMIT" ]; then
    echo "build-sde-apps: the source is not at $COMMIT" >&2; exit 1
fi
for p in "$ROOT"/packaging/sde-apps/patches/*.patch; do
    patch -s -p1 -d "$WORK/src" < "$p"
done
rm -rf -- "$WORK/src/.git"

# The build: SDE's own Debian packaging; the session components (SDE WM and
# compositor, fetched from the network) are left out, Edukasaun OS has
# Openbox and picom of Debian.
BUILD="cd $INSIDE/src && apt-get build-dep -y ./ && SDE_CMAKE_OPTIONS=-DSDE_BUILD_COMPONENTS=OFF \
DEB_BUILD_OPTIONS='parallel=$JOBS nocheck' dpkg-buildpackage -b -uc -us"
if [ -n "$CHROOT" ]; then
    mounted=
    for m in proc sys dev dev/pts; do
        if ! mountpoint -q "$CHROOT/$m"; then
            mount --bind "/$m" "$CHROOT/$m"; mounted="$m $mounted"
        fi
    done
    status=0
    chroot "$CHROOT" /usr/bin/env DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 \
        ${HTTPS_PROXY:+HTTPS_PROXY="$HTTPS_PROXY"} ${https_proxy:+https_proxy="$https_proxy"} \
        /bin/sh -c "$BUILD" || status=$?
    for m in $mounted; do umount "$CHROOT/$m"; done      # the last one first
    [ "$status" = 0 ] || exit "$status"
else
    DEBIAN_FRONTEND=noninteractive sh -c "$BUILD"
fi

mkdir -p "$ROOT/dist"
for app in $APPS; do
    found=
    for deb in "$WORK"/"${app}"_[0-9]*.deb; do
        [ -f "$deb" ] || continue
        cp "$deb" "$ROOT/dist/"; found=1
        echo "Built $ROOT/dist/$(basename "$deb")"
    done
    [ -n "$found" ] || { echo "build-sde-apps: no package of $app was built" >&2; exit 1; }
done
