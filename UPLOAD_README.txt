NOVA AI ARCHITECT - Android project setup

This package contains the Android app module and the missing root Gradle configuration files.

Upload/copy every item in this ZIP to the ROOT of your GitHub repository, preserving folders and filenames. Do not upload the outer ZIP file as a single file.

Included project files:
- settings.gradle
- gradle.properties
- build.gradle
- app/build.gradle
- app/src/main/AndroidManifest.xml
- app/src/main/java/com/nova/architect/MainActivity.java
- app/src/main/assets/index.html
- .github/workflows/android-build.yml
- gradle/wrapper/gradle-wrapper.properties

Build APK:
1. Push/commit the files to the main branch, or open GitHub Actions and run "Android Debug APK" manually.
2. Wait for the workflow to finish successfully.
3. Open the workflow run and download the artifact named "nova-ai-architect-debug-apk".

Note: This workflow installs Gradle 8.9 directly, so gradlew and gradle-wrapper.jar are not required for this GitHub Actions build. The app shell and local design-brief screen are included. Server-side AI image/3D generation requires a separately deployed backend and API configuration.
