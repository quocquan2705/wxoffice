; Inno Setup script to package the compiled Desktop Office into a single offline Windows .exe installer
#ifndef MyAppName
  #define MyAppName "WXOffice"
#endif
#ifndef MyAppPublisher
  #define MyAppPublisher "QuoccQuann (Zalo: 0773028365)"
#endif
#ifndef MyAppAuthor
  #define MyAppAuthor "QuoccQuann"
#endif
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\out\win_64\onlyoffice\desktopeditors"
#endif

[Setup]
AppId={{8F9E7B2A-4D1C-4E9B-9A3F-202600000001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
OutputDir=..\dist
OutputBaseFilename={#MyAppName}-Setup-x64
SetupIconFile=..\branding\wxoffice.ico
Compression=lzma2/fast
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a Desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\branding\wxoffice.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\DesktopEditors.exe"; IconFilename: "{app}\wxoffice.ico"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\DesktopEditors.exe"; IconFilename: "{app}\wxoffice.ico"; Tasks: desktopicon

[Registry]
; Pre-configure real Qt QSettings appdata (username=QuoccQuann, langid=vi-VN, uitheme=theme-dark, useai=false, autoupdatemode=none)
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "locale"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "titlebar"; ValueData: "custom"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "autoUpdateMode"; ValueData: "none"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "appdata"; ValueData: "@ByteArray(eyJ1c2VybmFtZSI6IlF1b2NjUXVhbm4iLCJsYW5naWQiOiJ2aS1WTiIsInVpdGhlbWUiOiJ0aGVtZS1kYXJrIiwiZWRpdG9yd2luZG93bW9kZSI6ZmFsc2UsInNwZWxsY2hlY2tkZXRlY3QiOiJhdXRvIiwidXNlZ3B1Ijp0cnVlLCJ1c2VhaSI6ZmFsc2UsInJlc3RhcnQiOmZhbHNlLCJjb3VudHJ5Ijoidm4iLCJ1aXNjYWxpbmciOiIwIiwiYXV0b3VwZGF0ZW1vZGUiOiJub25lIn0=)"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\ONLYOFFICE\DesktopEditors"; ValueType: string; ValueName: "locale"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\ONLYOFFICE\DesktopEditors"; ValueType: string; ValueName: "appdata"; ValueData: "@ByteArray(eyJ1c2VybmFtZSI6IlF1b2NjUXVhbm4iLCJsYW5naWQiOiJ2aS1WTiIsInVpdGhlbWUiOiJ0aGVtZS1kYXJrIiwiZWRpdG9yd2luZG93bW9kZSI6ZmFsc2UsInNwZWxsY2hlY2tkZXRlY3QiOiJhdXRvIiwidXNlZ3B1Ijp0cnVlLCJ1c2VhaSI6ZmFsc2UsInJlc3RhcnQiOmZhbHNlLCJjb3VudHJ5Ijoidm4iLCJ1aXNjYWxpbmciOiIwIiwiYXV0b3VwZGF0ZW1vZGUiOiJub25lIn0=)"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\DesktopEditors.exe"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
