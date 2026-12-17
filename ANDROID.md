# Android port — Zed

The Android implementation lives in `app/` and is intentionally separate from the existing Python desktop app.

## Current prototype

- Native Kotlin Android app.
- Requests Android's **Display over other apps** permission.
- Runs a foreground service while Zed is visible.
- Draws Zed from the existing sprite sheet at 4× pixel scale.
- Supports dragging the floating pet around the screen.
- Includes autonomous idle, walking, sitting, and sleeping behavior.
- Double-tap Zed to pause or resume without changing his current animation frame.

The app reuses the desktop sprite sheet directly from `pets/cat/assets/`; it does not duplicate the image.

## Build

1. Install Android Studio and its Android SDK Platform 35.
2. Open this repository folder in Android Studio.
3. Allow Gradle to sync and install any requested SDK components.
4. Connect an Android phone with USB debugging enabled.
5. Select the `app` run configuration and press Run.
6. On first launch, tap **Show Zed**, allow **Display over other apps**, then return to the app and tap **Show Zed** again.

## Notes

- Minimum supported Android version: Android 8.0 (API 26).
- The overlay uses `TYPE_APPLICATION_OVERLAY` and a foreground service.
- Android and device manufacturers can still stop background services; this is not a guarantee that the pet will remain alive forever.
- The initial version is a foundation: autonomous walking, sitting/sleeping, pause/resume, saved position, and richer controls are next.
