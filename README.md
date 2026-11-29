# Russet Hollow

A fox life simulator for Android. You play a red fox with three kits in the den: hunt mice and rabbits, drink at ponds, sleep in the den, avoid the coyote at night, and bring prey home until the kits are grown.

## Play in the browser

Open https://istatler.github.io/russet-hollow/ in Chrome on a phone. To get an app icon, open Chrome's menu and choose "Add to Home screen".

## Install

Download `RussetHollow.apk` from the [latest release](../../releases/latest) on an Android phone (7.0 or newer) and open it. Android will ask you to allow installs from your browser, and may show a Play Protect warning because the app is not from the Play Store.

## Build

`russet-hollow.html` is the whole game. `android/build.sh` wraps it in a WebView app and needs JDK 17+ and the Android SDK (platform 34, build-tools 34.0.0).
