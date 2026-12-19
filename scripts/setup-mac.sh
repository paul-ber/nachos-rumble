#!/usr/bin/env bash
set -euo pipefail

# Phase 0 macOS bootstrap script for Nachos Rumble 2 (Apple Silicon Mac).
# Installs only €0 / open-source or free-tier tools via Homebrew & Unity Hub CLI.
# Usage: ./scripts/setup-mac.sh

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$REPO_ROOT/scripts/_unity-env.sh"
UNITY_VERSION="$(read_unity_version)"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "FAIL: scripts/setup-mac.sh must be run on macOS." >&2
  exit 1
fi

echo "=== 1. Machine Audit (do not paste personal paths or serials into public docs) ==="
echo "macOS: $(sw_vers -productVersion) ($(sw_vers -buildVersion))"
echo "Chip: $(sysctl -n machdep.cpu.brand_string)"
echo "Unified Memory: $(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 )) GiB"
echo "Disk free on repo volume: $(df -h "$REPO_ROOT" | awk 'NR==2 {print $4}')"

echo ""
echo "=== 2. Verify Homebrew & install free/OSS dev tools ==="
if ! command -v brew >/dev/null 2>&1; then
  echo "FAIL: Homebrew not found. Install from https://brew.sh first." >&2
  exit 1
fi

BREW_FORMULAE=(git-lfs gh uv gitleaks pre-commit)
for pkg in "${BREW_FORMULAE[@]}"; do
  if ! brew list "$pkg" >/dev/null 2>&1; then
    brew install "$pkg"
  else
    echo "Already installed: $pkg"
  fi
done

BREW_CASKS=(dotnet-sdk unity-hub blender)
for cask in "${BREW_CASKS[@]}"; do
  if ! brew list --cask "$cask" >/dev/null 2>&1; then
    brew install --cask "$cask"
  else
    echo "Already installed (cask): $cask"
  fi
done

echo ""
echo "=== 3. Install CSharpier (.NET global tool) ==="
export PATH="$HOME/.dotnet/tools:$PATH"
if ! command -v csharpier >/dev/null 2>&1; then
  dotnet tool install -g csharpier --version 1.4.2
fi
csharpier --version

echo ""
echo "=== 4. Verify GitHub identity (must be paul-ber) ==="
gh auth status --hostname github.com >/dev/null 2>&1 || true
gh auth switch --hostname github.com --user paul-ber
gh auth status --hostname github.com >/dev/null 2>&1
if [[ "$(gh api user --jq .login)" != "paul-ber" ]]; then
  echo "FAIL: activate the paul-ber account before continuing." >&2
  exit 1
fi

echo ""
echo "=== 5. Configure local-only git identity, hooks, LFS, and UnityYAMLMerge ==="
cd "$REPO_ROOT"
./scripts/configure-git-local

echo ""
echo "=== 6. Install Unity ${UNITY_VERSION} + Windows (Mono), Linux, and macOS modules ==="
export PATH="${UNITY_CLI_HOME:-$HOME/.unity}/bin:$PATH"
if ! command -v unity >/dev/null; then
  echo "Open Unity Hub to finish installing the Unity CLI, then rerun setup." >&2
  exit 1
fi

# The Apple Silicon editor ships the native Mac player. Request only the cross-build modules.
if find_unity_binary >/dev/null; then
  unity install-modules --editor-version "$UNITY_VERSION" -m windows-mono linux-mono
else
  unity install "$UNITY_VERSION" --architecture arm64 -m windows-mono linux-mono
fi
require_unity_binary

# Install Microsoft.Unity.Analyzers (MIT) for Roslyn compile-time enforcement
./tools/install-unity-analyzers.sh

# Re-run local git config now that UnityYAMLMerge is installed
./scripts/configure-git-local

echo ""
echo "=== 7. Next manual steps for Paul ==="
cat <<'NEXT'
1. Open Unity Hub once, sign in with your personal Unity account, and activate your free Personal license.
2. Initialize authentic Unity .meta files and generate the empty Bootstrap scene:
     ./scripts/verify-bootstrap
3. Open game/ in Unity Editor once, then verify CoplayDev MCP for Unity:
   - Package is declared in game/Packages/manifest.json (MIT-licensed CoplayDev/unity-mcp).
   - Start the MCP bridge from Window -> MCP for Unity, then run the verification checklist in docs/research/tooling.md (read console, enter Play mode, take screenshot).
NEXT
