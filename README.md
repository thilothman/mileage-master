# Mileage Master - bike mileage tracker (Android)

A small Android app I use to measure the real mileage of my own bike. You photograph the odometer, the app reads the number off the meter, and it works out the mileage between fills. It works with no data connection.

I built it because the number on the bike's meter and the number on paper never agreed. Now I photograph the meter at every fill and at every "tank empty", and the app does the arithmetic.

## What it does

- **Photo the odometer** with the camera. The number is read on the device (Google ML Kit text recognition, so it works offline), and you can drag a box around just the digits before it reads, because a bike meter has other numbers printed on it.
- **Log a fill**: the odometer reading plus how much petrol you bought (in rupees). The price per litre is filled in from the current price, and each old entry keeps the price it was logged at.
- **End reading / "petrol finished"**: log the reading when the tank runs dry without logging a new fill, so a mileage calculation can be closed.
- **History**: every reading saved with the date and time it was saved, the time of the photo, and the time the value was last edited. No typing dates.
- **Offline first**: the readings live on the phone. Only the petrol price needs a connection, and only when you want it refreshed.
- The bike's last white digit is hundreds of metres, so 23,772.3 km is written 23772.3 and the app keeps that decimal.

## How it is built

- The app is a WebView shell around a single-page UI: `app/index.html` holds the whole interface and `app/assets/logic.js` holds the storage, mileage maths and the camera/scan flow.
- `tools/build.py` repacks the base APK with the edited `index.html` and `logic.js` and signs it; `tools/patch.py` applies the manifest/dex patch; `tools/S.java` is the small Java signer that re-signs the APK with the existing certificate so updates install over the old app.
- Scan engine: Google ML Kit Text Recognition, on device.

## Building it

1. Put a base APK in the path `build.py` expects and run `python3 tools/build.py <base.apk> <out.apk> app/index.html app/assets/logic.js`.
2. Keep the signing key safe: Android refuses to install an update signed with a different key. This is exactly the mistake I made once with this app, and I had to build a second app (Petrol Log 2) beside the first.

## Status

Working and installed on my phone as **Mileage Master**. This repo holds the last saved source archive (v0.9b of Petrol Log 2, which became Mileage Master); the v1.1 build on the phone differs only in naming and small UI fixes.

## Repo layout

```
app/index.html          the whole UI
app/assets/logic.js     storage, mileage maths, camera scan
app/AndroidManifest.xml manifest of the wrapper
tools/build.py          repack + sign
tools/patch.py          manifest/dex patch
tools/S.java            APK re-signer
```
