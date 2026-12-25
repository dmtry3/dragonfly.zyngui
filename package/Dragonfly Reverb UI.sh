#!/bin/bash
source "${ZYNTHIAN_DIR:-/zynthian}/zynthian-packages/zynpackage_lib.sh"

PACKAGE_TYPE="lv2_widget"
GITHUB="dmtry3/dragonfly.zyngui"
VERSION=""
BUNDLE="dragonfly.zyngui.lv2"

zynpackage_main "$@"
