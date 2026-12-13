#!/bin/sh
# Builds the release zip: dist/taz-wanted-hd-<version>.zip with the DLL, upscaled textures, videos
# and character models (from extracted/, made by tools/pak.py, upscale.py, videos.py and meshpack.py),
# install.sh, README and license, and dist/taz-wanted-hd-<version>-setup.exe, the one-file Windows
# installer carrying the same DLL and taz-hd folder.
# usage: tools/package.sh <version> [<reviewed taz-hd folder> <DXVK release folder>]
set -e
[ "$#" = 1 ] || [ "$#" = 3 ] || { echo "usage: $0 version [taz-hd-dir dxvk-dir]" >&2; exit 1; }
cd "$(dirname "$0")/.."
v=${1:?usage: package.sh <version>}
out=dist/taz-wanted-hd-$v
make build/d3d8.dll installer
rm -rf "$out" "$out.zip"
mkdir -p "$out/taz-hd"
cp build/d3d8.dll package/install.sh "$out/"
if [ "$#" = 3 ]; then
    test -f "$2/look/scene01/scene.bin"
    cp -r "$2/fingerprints.tsv" "$2/textures" "$2/videos" "$2/meshes" "$2/look" "$out/taz-hd/"
    if [ ! -f "$out/taz-hd/look/scene00/scene.bin" ]; then
        python3 tools/look/opening.py "$out/taz-hd/look"
    fi
    mkdir "$out/taz-hd/dxvk"
    cp "$3/x32/d3d9.dll" "$out/taz-hd/dxvk/dxvk-d3d9.dll"
    cp "$3/LICENSE" "$out/taz-hd/dxvk/LICENSE.txt"
else
    cp extracted/textures/fingerprints.tsv "$out/taz-hd/"
    cp -r extracted/upscaled "$out/taz-hd/textures"
    mkdir -p "$out/taz-hd/videos"
    for d in extracted/videos/*/; do cp -r "$d" "$out/taz-hd/videos/"; done
    mkdir -p "$out/taz-hd/meshes"
    cp extracted/meshes/out/*.bin "$out/taz-hd/meshes/"
fi
python3 tools/look/signs.py "$out/taz-hd/textures"
sed "s/VERSION/$v/" package/README.txt > "$out/README.txt"
cp LICENSE "$out/LICENSE.txt"
mkdir -p "$out/taz-hd/licenses" # d3d8to9 is compiled into the DLL; its BSD-2 notice ships with it
cp third_party/d3d8to9/LICENSE.md "$out/taz-hd/licenses/d3d8to9-LICENSE.txt"
(cd "$out" && zip -qr -0 "../taz-wanted-hd-$v.zip" .) # PNG and JPEG don't compress further
tools/pack-installer.py build/installer.exe "$out" "$out-setup.exe"
ls -la "$out.zip"
