#!/bin/sh
# WikiThing boot logo installer. Checks everything before writing, verifies
# after writing, and puts the previous logo back on its own if anything is off.
#   install:  sh install-logo.sh
#   undo:     sh install-logo.sh restore
# Needs logo-original.img, logo-wikithing.img and logo-checksums.txt (from
# make_logo.py) in this folder, and the Car Thing connected over adb.
cd "$(dirname "$0")" || exit 1
[ -f logo-checksums.txt ] || { echo "STOP: run make_logo.py first. Nothing written."; exit 1; }
. ./logo-checksums.txt
NEW=$WIKITHING; OLD=$ORIGINAL
if command -v md5 >/dev/null 2>&1; then sum_local() { md5 -q "$1"; }; else sum_local() { md5sum "$1" | cut -d' ' -f1; }; fi
if [ "$1" = "restore" ]; then WANT=$OLD; FROM=$NEW; FILE=logo-original.img; BACK=logo-wikithing.img
else WANT=$NEW; FROM=$OLD; FILE=logo-wikithing.img; BACK=logo-original.img; fi

echo "1/4 Checking the files on this computer..."
[ "$(sum_local logo-wikithing.img)" = "$NEW" ] || { echo "STOP: logo-wikithing.img is damaged. Nothing written."; exit 1; }
[ "$(sum_local logo-original.img)" = "$OLD" ] || { echo "STOP: logo-original.img is damaged. Nothing written."; exit 1; }
adb get-state >/dev/null 2>&1 || { echo "STOP: Car Thing not connected. Nothing written."; exit 1; }

echo "2/4 Copying both files to the Car Thing..."
adb push logo-wikithing.img logo-original.img /tmp/ >/dev/null || { echo "STOP: copy failed. Nothing written."; exit 1; }

echo "3/4 Checking, then writing..."
adb shell "
L=/dev/logo
sum() { md5sum \$1 | cut -d' ' -f1; }
fresh() { sync; echo 3 > /proc/sys/vm/drop_caches; sum \$L; }
[ \"\$(sum /tmp/logo-wikithing.img)\" = $NEW ] || { echo 'STOP: copy on Car Thing is damaged. Nothing written.'; exit 1; }
[ \"\$(sum /tmp/logo-original.img)\" = $OLD ] || { echo 'STOP: copy on Car Thing is damaged. Nothing written.'; exit 1; }
CUR=\$(fresh)
if [ \"\$CUR\" = $WANT ]; then echo 'Already installed. Nothing to do.'; rm -f /tmp/logo-*.img; exit 0; fi
[ \"\$CUR\" = $FROM ] || { echo 'STOP: boot logo area is not in the expected state. Nothing written.'; exit 1; }
dd if=/tmp/$FILE of=\$L bs=1M 2>/dev/null
if [ \"\$(fresh)\" = $WANT ]; then echo 'OK: written and verified.'; rm -f /tmp/logo-*.img; exit 0; fi
echo 'Write did not verify. Restoring the previous logo...'
dd if=/tmp/$BACK of=\$L bs=1M 2>/dev/null
if [ \"\$(fresh)\" = $FROM ]; then echo 'Restored. Do NOT reboot yet; check the steps and try again.'; else echo 'RESTORE FAILED. Do NOT reboot or unplug.'; fi
exit 1
"
RC=$?
echo "4/4 Done."
[ $RC -eq 0 ] && echo "Now run: adb reboot"
exit $RC
