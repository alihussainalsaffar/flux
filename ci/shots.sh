#!/bin/bash
set -u; mkdir -p shots; R=$PWD; export SHOT_PASS=demo-$RANDOM$RANDOM
(cd ci && npx firebase emulators:start --project demo-flux --only auth,firestore --config firebase.json > "$R/shots/emulators.log" 2>&1 &)
for i in $(seq 60); do curl -s 127.0.0.1:8080 >/dev/null && curl -s 127.0.0.1:9099 >/dev/null && break; sleep 2; done
(cd ci && FIRESTORE_EMULATOR_HOST=127.0.0.1:8080 FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099 node seed.mjs) || exit 1
UD=$(xcrun simctl list devices available | grep -E "iPhone 1[67] Pro \(" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl bootstatus "$UD" -b >/dev/null
xcrun simctl status_bar "$UD" override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3
xcrun simctl install "$UD" "$(ls -d dd/Build/Products/Debug-iphonesimulator/*.app | head -1)"
shot(){ n=$1; mail=$2; st=$3; xcrun simctl terminate "$UD" flux.com.Flux 2>/dev/null
  SIMCTL_CHILD_SHOT_PASS=$SHOT_PASS SIMCTL_CHILD_SHOT_EMAIL=$mail SIMCTL_CHILD_SHOT_STEPS=$st xcrun simctl launch --stdout="$R/shots/$n.log" --stderr="$R/shots/$n.err" "$UD" flux.com.Flux
  c=$(echo "$st" | tr -cd , | wc -c); sleep $((16 + 3*c)); xcrun simctl io "$UD" screenshot "shots/$n.png" 2>/dev/null; }
S=seeker@demo.test; P=p1@demo.test; A=admin@demo.test
shot 00-warm "" ""; shot 01-login "" ""; shot 02-signup "" "button:Sign Up"
shot 03-home $S ""; shot 04-home-down $S "scroll:420"; shot 05-service $S "cell:2:0"; shot 05b-service $S "cell:1:0"
shot 06-bookings $S "tab:1"; shot 07-messages $S "tab:2"; shot 08-chat $S "tab:2,cell:0:0"; shot 09-profile $S "tab:3"
shot 10-requests $P "tab:1"; shot 11-availability $P "tab:2"; shot 12-provider $P "tab:4"; shot 13-packages $P "tab:4,push:ServicePackages:ServicePackagesListViewController"
shot 14-admin $A ""; shot 15-admin2 $A "tab:1"; shot 16-favorites $S "tab:3,push:Favorites:FavoritesViewController"; shot 17-history $S "tab:3,push:History:HistoryViewController"
ls -la shots
