#!/usr/bin/env bash
# Downloads a pinned mcp-publisher release.
set -euo pipefail
MCP_PUBLISHER_VERSION="${MCP_PUBLISHER_VERSION:-v1.8.28}"
os="$(uname -s | tr '[:upper:]' '[:lower:]')"
arch="$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')"
archive="mcp-publisher_${os}_${arch}.tar.gz"
base_url="https://github.com/modelcontextprotocol/registry/releases/download/${MCP_PUBLISHER_VERSION}"

curl --fail --location --silent --show-error --output "$archive" "$base_url/$archive"
tar xzf "$archive" mcp-publisher
rm -f "$archive"
