#!/bin/bash
# Sony A7 IV (firmware 6.02): scoped 3:2 NRT XML sidecar + Long-GOP AVC level fix (xml3x2_v1).
# OFFLINE-EMULATED ONLY - NOT YET RUN ON PHYSICAL A7 IV HARDWARE (identical mechanism hardware-proven on ZV-E1 2.02).
# Writes TEMPORARY bytes into libmpr.so RAM (cave at 0x6e1c0 FIRST, AVC level at 0x222750 SECOND, hook at 0x252fdc LAST).
# Put back with xml3x2_putback.command or a 10-second cold boot (battery out).
VERSION="2.1"
printf '\033]0;%s\007' "A7 IV 3:2 XML sidecar + AVC level fix - kit $VERSION"
echo "==== A7 IV 3:2 XML sidecar + AVC level fix (xml3x2_v1), kit $VERSION ===="
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" --xml3x2-only "$@"
