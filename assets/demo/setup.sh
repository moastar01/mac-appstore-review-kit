#!/usr/bin/env bash
# Builds the throw-away folder the demo is recorded in. Everything is synthetic.
#   setup.sh <dir> [en|zh]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$HERE/../.."
DIR="${1:?usage: setup.sh <dir> [en|zh]}"
LANGX="${2:-en}"
rm -rf "$DIR"; mkdir -p "$DIR"
python3 "$REPO/tests/make_fixtures.py" "$DIR/_fx" >/dev/null
cp -R "$DIR/_fx/BadMac.app" "$DIR/BadMac.app"
rm -rf "$DIR/_fx"
# The fixture ships with many errors. Fix the four boring Info.plist ones so the
# interesting findings (updater, sandbox, signing) are the first ones on screen.
python3 - "$DIR/BadMac.app/Contents/Info.plist" <<'PY'
import plistlib, sys
p = sys.argv[1]
d = plistlib.load(open(p, "rb"))
d.update({"CFBundleIdentifier": "com.example.badmac", "CFBundleShortVersionString": "1.2.0", "CFBundleVersion": "7", "CFBundleIconFile": "AppIcon"})
plistlib.dump(d, open(p, "wb"))
PY
cp "$HERE/rejection.$LANGX.txt" "$DIR/rejection.txt"
# the commands typed in the animation are "python3 preflight.py" / "python3 explain.py"
for n in preflight explain; do
  python3 - "$DIR/$n.py" "$n" "$HERE/pace.py" <<'PY'
import sys
out, name, pace = sys.argv[1:4]
open(out, "w").write("import sys\nsys.argv = [%r, %r] + sys.argv[1:]\nexec(compile(open(%r).read(), %r, 'exec'))\n" % (pace, name + ".py", pace, pace))
PY
done
echo "$DIR"
