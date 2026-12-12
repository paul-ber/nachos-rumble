#!/usr/bin/env bash
# Verify the owner-approved compile-time tool. A checkout without smudging may
# still contain the Git LFS pointer, so permit restoration from the same NuGet.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

dest = Path("game/Assets/Analyzers/Microsoft.Unity.Analyzers.dll")
version = "1.28.0"
url = f"https://api.nuget.org/v3-flatcontainer/microsoft.unity.analyzers/{version}/microsoft.unity.analyzers.{version}.nupkg"
package_hash = "8b5fcfc94090a5d925a84c78b0091962a8accd682ef978c4753cffbc01cefb21"
dll_hash = "3722b8cf9343594c457867bdf09890443465900239a0ed9fbfcd4754f26652ee"

if dest.is_file():
    current = dest.read_bytes()
    if hashlib.sha256(current).hexdigest() == dll_hash:
        print(f"PASS: installed Microsoft.Unity.Analyzers {version} verified.")
        raise SystemExit(0)
    if not current.startswith(f"version https://git-lfs.github.com/spec/v1\noid sha256:{dll_hash}\n".encode()):
        raise SystemExit("FAIL: existing analyzer differs from the approved DLL. Refusing to overwrite it.")

with urlopen(url, timeout=45) as response:
    package = response.read()
if hashlib.sha256(package).hexdigest() != package_hash:
    raise SystemExit("FAIL: unexpected analyzer package digest.")
with ZipFile(io.BytesIO(package)) as archive:
    dll = archive.read(f"analyzers/dotnet/cs/{dest.name}")
if hashlib.sha256(dll).hexdigest() != dll_hash:
    raise SystemExit("FAIL: unexpected analyzer DLL digest.")
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(dll)
print(f"PASS: restored and verified Microsoft.Unity.Analyzers {version}.")
PY
