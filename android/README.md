# AutoEarn AI for Android

The Android client is a secure WebView wrapper for the shared AutoEarn AI server. On first launch, enter the deployed HTTPS server URL. The app does not embed API keys or store provider credentials.

Build in CI with the repository's Build Android APK workflow. The server must be deployed separately with HTTPS before the phone can connect. Do not use a public unauthenticated server; authentication and HTTPS deployment are required before exposing real client data.
