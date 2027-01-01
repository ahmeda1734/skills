#!/bin/sh
# Ours, not the maker's: put the whole toolchain into a Linux cloud session (Ubuntu 24.04), build and render included.
# The maker's setup.sh stops at authoring on Linux. Tried 2027-01-01: build and review of the fire example.
# It installs free software into this session only (about 300 MB). Tell the person first.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
T=${EFFEKSEER_VFX_HOME:-$HOME/.cache/effekseer-vfx}
GODOT_VERSION=4.7.2-stable
GODOT_SHA256=cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4
CORE_SHA256=6f059b9cce3a79c5bfe3df9c970cfe62fd72acf130083c7b81832d90f8d1335f

missing=""
[ -x /usr/lib/dotnet/dotnet ] || missing="$missing dotnet-runtime-10.0"
command -v xvfb-run >/dev/null 2>&1 || missing="$missing xvfb"
[ -f /usr/share/vulkan/icd.d/lvp_icd.x86_64.json ] || missing="$missing mesa-vulkan-drivers libvulkan1"
command -v ffmpeg >/dev/null 2>&1 || missing="$missing ffmpeg"
if [ -n "$missing" ]; then
  SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
  $SUDO apt-get update -qq >&2
  $SUDO apt-get install -y -qq $missing >&2
fi

mkdir -p "$T/downloads" "$T/effekseer" "$T/godot"
# fetch URL SHA256 FILE
fetch() {
  if [ ! -f "$3" ] || [ "$(sha256sum "$3" | cut -d' ' -f1)" != "$2" ]; then
    curl -sSL --fail -o "$3.part" "$1"
    [ "$(sha256sum "$3.part" | cut -d' ' -f1)" = "$2" ] || { echo "Checksum mismatch for $1" >&2; exit 1; }
    mv "$3.part" "$3"
  fi
}
fetch https://github.com/effekseer/Effekseer/releases/download/1807/Effekseer1.80.7Win.zip "$CORE_SHA256" "$T/downloads/Effekseer1.80.7Win.zip"
fetch "https://github.com/godotengine/godot/releases/download/$GODOT_VERSION/Godot_v${GODOT_VERSION}_linux.x86_64.zip" "$GODOT_SHA256" "$T/downloads/godot-$GODOT_VERSION.zip"
unzip -q -o "$T/downloads/Effekseer1.80.7Win.zip" -d "$T/effekseer"
unzip -q -o "$T/downloads/godot-$GODOT_VERSION.zip" -d "$T/godot"
chmod +x "$T/godot/Godot_v${GODOT_VERSION}_linux.x86_64"
ln -sfn /usr/lib/dotnet "$T/dotnet"

[ -x "$T/venv/bin/python" ] || python3 -m venv "$T/venv"
"$T/venv/bin/python" -m pip install --quiet -r "$HERE/requirements.lock.txt" >&2

cat <<EOM
Ready. In this shell:
  export EFFEKSEER_VFX_HOME="$T" GODOT="$T/godot/Godot_v${GODOT_VERSION}_linux.x86_64"
  sh "$HERE/vfx" --project <game folder> init
Everything that opens a window (review, sequence-review, preview) runs under a virtual screen:
  xvfb-run -a -s "-screen 0 1600x1000x24" sh "$HERE/vfx" --project <game folder> review --ids <ID>
EOM
