#!/usr/bin/env bash
# Downloads a pinned mcp-publisher release (Linux x64, the CI runner) and checks its SHA-256.
set -euo pipefail
version="v1.8.28"
sha256="8ba42ca239ce11eea875c006dd258e7992ee0bbac2ebc8adcb3a5aeeb9493943"
archive="mcp-publisher_linux_amd64.tar.gz"

curl --fail --location --silent --show-error --output "$archive" \
  "https://github.com/modelcontextprotocol/registry/releases/download/${version}/${archive}"
echo "${sha256}  ${archive}" | sha256sum --check
tar xzf "$archive" mcp-publisher
rm -f "$archive"
