#!/usr/bin/env bash
set -euo pipefail

# Phase 0 macOS bootstrap script for Nachos Rumble 2 (Apple Silicon Mac).
# Installs only €0 / open-source or free-tier tools via Homebrew & Unity Hub CLI.
# Usage: ./scripts/setup-mac.sh

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNITY_VERSION="6000.7.0f1"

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
if ! command -v csharpier >/dev/null 2>&1; then
  dotnet tool install -g csharpier --version 1.4.2
fi
export PATH="$HOME/.dotnet/tools:$PATH"
csharpier --version

echo ""
echo "=== 4. Verify GitHub identity (must be paul-ber) ==="
gh auth switch --hostname github.com --user paul-ber || true
gh auth status

echo ""
echo "=== 5. Configure local-only git identity, hooks, LFS, and UnityYAMLMerge ==="
cd "$REPO_ROOT"
./scripts/configure-git-local

echo ""
echo "=== 6. Install Unity ${UNITY_VERSION} + Windows (Mono), Linux, and macOS modules ==="
UNITY_HUB="/Applications/Unity Hub.app/Contents/MacOS/Unity Hub"
if [[ ! -x "$UNITY_HUB" ]]; then
  echo "FAIL: Unity Hub binary not found at '$UNITY_HUB'." >&2
  exit 1
fi

"$UNITY_HUB" -- --headless install \
  --version "$UNITY_VERSION" \
  --architecture arm64 \
  --module windows-mono \
  --module linux-il2cpp \
  --module mac-mono || true

# Install Microsoft.Unity.Analyzers (MIT) for Roslyn compile-time enforcement
./tools/install-unity-analyzers.sh

# Re-run local git config now that UnityYAMLMerge is installed
./scripts/configure-git-local

echo ""
echo "=== 7. Next manual steps for Paul ==="
cat <<'NEXT'
1. Open Unity Hub once, sign in with your personal Unity account, and activate your free Personal license.
2. Initialize authentic Unity .meta files and generate the empty Bootstrap scene:
     ./scripts/bootstrap-unity-project
3. Verify local Unity toolchain:
     ./scripts/compile
     ./scripts/test editmode
     ./scripts/lint
4. Open game/ in Unity Editor once, then verify CoplayDev MCP for Unity:
   - Package is declared in game/Packages/manifest.json (MIT-licensed CoplayDev/unity-mcp).
   - Start the MCP bridge from Window -> MCP for Unity, then run the verification checklist in docs/research/tooling.md (read console, enter Play mode, take screenshot).
NEXT
