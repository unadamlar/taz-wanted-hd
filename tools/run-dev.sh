#!/bin/sh
# Launches the dev install with umu-run.
# --headless runs it inside an invisible gamescope screen, which keeps working while the desktop is
# locked; send input to gamescope's X display.
root=$(cd "$(dirname "$0")/.." && pwd) || exit 1
[ -f "$root/dev.env" ] && . "$root/dev.env"
: "${TAZ_GAME:?set TAZ_GAME in dev.env}" "${WINEPREFIX:?set WINEPREFIX in dev.env}"
export WINEPREFIX PROTONPATH GAMEID=umu-default WINEDLLOVERRIDES="d3d8=n,b"

cd "$TAZ_GAME" || exit 1
if [ "$1" = --headless ]; then
    # Muting playback alone leaves Wine probing desktop microphones.
    export WINEDLLOVERRIDES="$WINEDLLOVERRIDES;winepulse.drv="
    export ALSA_CONFIG_PATH="$root/tools/headless-alsa.conf"
    exec gamescope --backend headless -W 2880 -H 1800 -w 2880 -h 1800 -- umu-run "$TAZ_GAME/taz.exe" Launched
fi
exec umu-run "$TAZ_GAME/taz.exe" Launched
