#!/usr/bin/env bash
# Build the site on the apps VM (no Ruby on the agent box).
# Usage: bash scripts/build.sh   [run from the repo root, on the VM]
set -euo pipefail

IMAGE=ruby:3.2
PWD_ABS="$(pwd)"

# Guard: the owner settled the /links/ design (notes + two buttons, no ranking slab).
# This fails the build rather than publishing a regression after an update.
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/check_links_page.py
fi


# _site is written by the container; if a previous build ran as root the
# local user cannot remove it, so clean it from a root container first.
docker run --rm -v "$PWD_ABS":/src alpine:latest \
  sh -c 'rm -rf /src/_site /src/.jekyll-cache' >/dev/null

# First run on a fresh checkout installs gems into vendor/bundle (persisted).
if [ ! -d vendor/bundle ]; then
  docker run --rm -v "$PWD_ABS":/src -w /src "$IMAGE" \
    bash -c 'gem install bundler -q --no-document && bundle install --quiet'
fi

# BUNDLE_PATH is passed as an env var on purpose: .bundle/config does not
# survive every rebuild, and without it bundler reports
# "bundler: command not found: jekyll".
docker run --rm \
  -e BUNDLE_PATH=/src/vendor/bundle \
  -u "$(id -u):$(id -g)" \
  -v "$PWD_ABS":/src -w /src "$IMAGE" \
  bash -c 'bundle exec jekyll build'

echo "built: $PWD_ABS/_site"

# Guard the footer after the build: six icons, the right targets, no leftovers.
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/check_footer.py "$PWD_ABS/_site/index.html"
fi
