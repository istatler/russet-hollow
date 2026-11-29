#!/usr/bin/env bash
# Builds RussetHollow.apk from ../russet-hollow.html without Gradle.
# Needs: JDK 17+ and the Android SDK (platforms;android-34, build-tools;34.0.0).
set -euo pipefail
cd "$(dirname "$0")"
export JAVA_HOME="${JAVA_HOME_17:-/c/Program Files/Eclipse Adoptium/jdk-21.0.8.9-hotspot}"
export PATH="$JAVA_HOME/bin:$PATH"
SDK="${ANDROID_SDK_ROOT:-$LOCALAPPDATA/Android/Sdk}"
BT="$SDK/build-tools/34.0.0"
JAR="$SDK/platforms/android-34/android.jar"

rm -rf build assets && mkdir -p build/classes build/gen assets

# The game page is a fragment; wrap it in a full document for the WebView.
{
  printf '%s' '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover"><style>:root{padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0}[hidden]{display:none!important}</style></head><body>'
  cat ../russet-hollow.html
  printf '%s' '</body></html>'
} > assets/index.html

"$BT/aapt2.exe" compile --dir res -o build/res.zip
"$BT/aapt2.exe" link -o build/base.apk -I "$JAR" --manifest AndroidManifest.xml -A assets \
  --java build/gen --min-sdk-version 24 --target-sdk-version 34 \
  --version-code 1 --version-name 1.0 build/res.zip
javac --release 11 -Xlint:-options -cp "$JAR" -d build/classes \
  src/com/russethollow/game/MainActivity.java build/gen/com/russethollow/game/R.java
"$BT/d8.bat" --lib "$JAR" --min-api 24 --output build $(find build/classes -name '*.class')
(cd build && "$BT/aapt.exe" add base.apk classes.dex > /dev/null)
"$BT/zipalign.exe" -f 4 build/base.apk build/aligned.apk

# Self-signed key, kept beside the project so later builds install as updates.
if [ ! -f russet-hollow.keystore ]; then
  keytool -genkeypair -keystore russet-hollow.keystore -storepass android -keypass android \
    -alias russet -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Russet Hollow" > /dev/null 2>&1
fi
"$BT/apksigner.bat" sign --ks russet-hollow.keystore --ks-pass pass:android --key-pass pass:android \
  --out ../RussetHollow.apk build/aligned.apk
"$BT/apksigner.bat" verify --print-certs ../RussetHollow.apk | head -n 2
"$BT/aapt2.exe" dump badging ../RussetHollow.apk | grep -E "^(package|sdkVersion|targetSdkVersion|application-label:|launchable-activity)"
ls -l ../RussetHollow.apk
