#!/usr/bin/env bash
set -euo pipefail

# Downloads Microsoft.Unity.Analyzers (MIT license) from NuGet into game/Assets/Analyzers/
# for Roslyn compile-time enforcement with -warnaserror.
# Note: Run on macOS / CI before building if you prefer fetching instead of committing DLLs in LFS.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${UNITY_ANALYZERS_VERSION:-1.28.0}"
DEST="${REPO_ROOT}/game/Assets/Analyzers"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

URL="https://api.nuget.org/v3-flatcontainer/microsoft.unity.analyzers/${VERSION}/microsoft.unity.analyzers.${VERSION}.nupkg"
echo "Downloading Microsoft.Unity.Analyzers ${VERSION} (MIT)..."
curl -fsSL "$URL" -o "${TMP_DIR}/pkg.nupkg"
python3 - "${TMP_DIR}/pkg.nupkg" "$DEST" <<'PY'
import pathlib, sys, zipfile
nupkg, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
dest.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(nupkg) as zf:
    for name in zf.namelist():
        if name.startswith("analyzers/dotnet/cs/") and name.endswith(".dll"):
            out = dest / pathlib.Path(name).name
            out.write_bytes(zf.read(name))
            print(f"Extracted {out}")
PY
echo "PASS: Microsoft.Unity.Analyzers ${VERSION} extracted to ${DEST}."
echo "In Unity Editor, ensure each DLL .meta has assetLabels: [RoslynAnalyzer] and no platform targets selected."
