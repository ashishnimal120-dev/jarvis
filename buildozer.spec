[app]

# (str) Title of your application
title = JARVIS AI

# (str) Package name
package.name = jarvis_ai

# (str) Package domain (needed for android/ios packaging)
package.domain = org.jarvis

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,env

# (str) Main entry point of the application
# We use mobile_main.py as the entry point for Android
source.include_patterns = assets/*,images/*

# (str) Application versioning (method 1)
version = 1.0.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy==2.3.0,plyer,requests

# (str) Custom source folders for requirements
# bùildozer.spec can also specify where to find custom modules
# requirements.source.kivy = ../../kivy

# (list) Permissions
android.permissions = INTERNET, RECORD_AUDIO, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK will support.
android.minapi = 21

# (str) Android NDK version to use
#android.ndk = 25b

# (str) Android SDK directory
#android.sdk_path = 

# (str) Android NDK directory
#android.ndk_path = 

# (bool) Use --private data storage (True) or --dir public storage (False)
#android.private_storage = True

# (str) Android entry point, default is to use main.py
android.entrypoint = mobile_main.py

# (list) List of service to declare
#services = NAME:ENTRYPOINT_PY

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

# (list) Supported orientations
# Valid values are: landscape, portrait, portrait-upside-down, landscape-reverse
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Android additional libraries to copy into libs/armeabi
#android.add_libs_armeabi = lib/armeabi/libtest.so

# (str) Android logcat filters to use
#android.logcat_filters = *:S python:D

# (str) Android architecture to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a, armeabi-v7a

# (bool) enables Android auto backup feature (Android API >= 23)
android.allow_backup = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = off, 1 = on)
warn_on_root = 1

# (str) Path to build artifacts
#build_dir = ./.buildozer

# (str) Path to bin directory
#bin_dir = ./bin
