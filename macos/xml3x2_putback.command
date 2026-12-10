#!/bin/bash
# Sony A7 IV (firmware 6.02): put back xml3x2_v1 (restores hook 0x252fdc FIRST, then AVC level and cave in libmpr.so).
VERSION="2.1"
printf '\033]0;%s\007' "A7 IV put back 3:2 XML sidecar + AVC level fix - kit $VERSION"
echo "==== A7 IV put back xml3x2_v1, kit $VERSION ===="
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" --xml3x2-putback "$@"
