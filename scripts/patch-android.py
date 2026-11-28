#!/usr/bin/env python3
"""Ajusta o projeto Android gerado pelo Capacitor:
 - declara as permissões que o ROTTA usa (microfone, localização, notificações, alarmes...)
 - registra o retorno do login Google (esquema app.capiplus.rotina)
 - cria o ícone pequeno das notificações
Se a permissão não estiver no AndroidManifest, o Android nem mostra a opção em
Configurações > Apps > ROTTA > Permissões (era esse o problema do microfone)."""
import pathlib, re, sys

mf = pathlib.Path("android/app/src/main/AndroidManifest.xml")
s = mf.read_text(encoding="utf-8")

perms = [
    "android.permission.INTERNET",
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.RECORD_AUDIO",
    "android.permission.MODIFY_AUDIO_SETTINGS",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.VIBRATE",
    "android.permission.RECEIVE_BOOT_COMPLETED",
    "android.permission.SCHEDULE_EXACT_ALARM",
]
features = ["android.hardware.microphone", "android.hardware.location.gps"]

add = ""
for p in perms:
    if f'android:name="{p}"' not in s:
        add += f'    <uses-permission android:name="{p}" />\n'
for f in features:
    if f'android:name="{f}"' not in s:
        add += f'    <uses-feature android:name="{f}" android:required="false" />\n'

if "<application" not in s:
    sys.exit("AndroidManifest.xml sem <application>: formato inesperado")
s = s.replace("<application", add + "    <application", 1)

intent = '''            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="app.capiplus.rotina" />
            </intent-filter>
'''
if 'android:scheme="app.capiplus.rotina"' not in s:
    idx = s.find("</activity>")
    if idx < 0:
        sys.exit("AndroidManifest.xml sem </activity>: formato inesperado")
    s = s[:idx] + intent + "        " + s[idx:]

mf.write_text(s, encoding="utf-8")

drawable = pathlib.Path("android/app/src/main/res/drawable")
drawable.mkdir(parents=True, exist_ok=True)
(drawable / "ic_stat_rotta.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFFFF"
        android:pathData="M12,2C6.48,2 2,6.48 2,12s4.48,10 10,10 10,-4.48 10,-10S17.52,2 12,2zM12,6l3.2,8.2L12,12.6 8.8,14.2z" />
</vector>
''', encoding="utf-8")
print("AndroidManifest.xml e ícone de notificação ajustados.")
