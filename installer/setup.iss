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
; Pre-configure default Author Name, Vietnamese UI, and Modern Dark Mode theme (both WXOffice & legacy org keys)
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "UserName"; ValueData: "{#MyAppAuthor}"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "UIlang"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "UITheme"; ValueData: "theme-dark"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\ONLYOFFICE\DesktopEditors"; ValueType: string; ValueName: "UserName"; ValueData: "{#MyAppAuthor}"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\ONLYOFFICE\DesktopEditors"; ValueType: string; ValueName: "UIlang"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\ONLYOFFICE\DesktopEditors"; ValueType: string; ValueName: "UITheme"; ValueData: "theme-dark"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\DesktopEditors.exe"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
