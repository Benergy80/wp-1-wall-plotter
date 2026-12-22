#!/bin/sh
# Fetches Marlin 2.1.3 if it is not here, copies the two config files in and builds for the Mini-Rambo.
set -e
cd "$(dirname "$0")"
if [ ! -d Marlin-2.1.3 ]; then
  curl -sL https://github.com/MarlinFirmware/Marlin/archive/refs/tags/2.1.3.tar.gz | tar xz
fi
cp config/Configuration.h config/Configuration_adv.h Marlin-2.1.3/Marlin/
cd Marlin-2.1.3
uvx platformio run -e rambo "$@"      # add: -t upload   to flash over USB
cp .pio/build/rambo/firmware.hex ../wall-plotter-minirambo.hex
