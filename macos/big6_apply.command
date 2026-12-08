#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only. Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
# Sony A7 IV (firmware 6.02): Sony's HOME function on the movie custom keys, so a key opens the Big 6 Home Screen (big6_v1).
# Then MENU > Setup > Operation Customize > Movie Custom Key/Dial Set. > [a key other than C3] > Setup > Operation Customize > HOME. Ran on an A7 IV: works.
# Writes TEMPORARY bytes into the camera's main-processor memory (one step). A cold boot (battery out for 10 seconds) returns it to stock.
VERSION="2.3"
printf '\033]0;%s\007' "A7 IV Big 6 Home Screen - kit $VERSION"
echo "==== A7 IV Big 6 Home Screen (big6_v1), kit $VERSION ===="
echo "A7 IV open gate test kit $VERSION (build 6c646ec3c117a5174a824716284af453) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern"
echo "GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk."
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" --big6-only "$@"
