#!/usr/bin/env bash
# Shared Unity CLI discovery helper sourced by scripts/compile, scripts/test, scripts/build.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNITY_PROJECT="${REPO_ROOT}/game"
PROJECT_VERSION_FILE="${UNITY_PROJECT}/ProjectSettings/ProjectVersion.txt"

read_unity_version() {
  if [[ -f "$PROJECT_VERSION_FILE" ]]; then
    awk -F': ' '/^m_EditorVersion:/ {print $2}' "$PROJECT_VERSION_FILE" | tr -d '\r'
  else
    echo "6000.7.0f1"
  fi
}

find_unity_binary() {
  if [[ -n "${UNITY_BIN:-}" && -x "${UNITY_BIN}" ]]; then
    echo "$UNITY_BIN"
    return 0
  fi

  local version
  version="$(read_unity_version)"

  local candidates=(
    "/Applications/Unity/Hub/Editor/${version}/Unity.app/Contents/MacOS/Unity"
    "${HOME}/Unity/Hub/Editor/${version}/Editor/Unity"
    "/opt/unity/Editor/Unity"
  )

  for c in "${candidates[@]}"; do
    if [[ -x "$c" ]]; then
      echo "$c"
      return 0
    fi
  done

  return 1
}

require_unity_binary() {
  local arch os version
  os="$(uname -s)"
  arch="$(uname -m)"
  version="$(read_unity_version)"

  if ! UNITY_BIN="$(find_unity_binary)"; then
    echo "FAIL: Unity Editor ${version} not found (host: ${os}/${arch})." >&2
    if [[ "$os" == "Linux" && ( "$arch" == "aarch64" || "$arch" == "arm64" ) ]]; then
      echo "BLOCKED: Unity Editor does not support Linux ARM64. Run on macOS (Apple Silicon) or x86_64 Linux / GameCI." >&2
    else
      echo "Install Unity ${version} via scripts/setup-mac.sh or set UNITY_BIN=/path/to/Unity." >&2
    fi
    exit 1
  fi
  export UNITY_BIN
}
