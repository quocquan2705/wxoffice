; Inno Setup script for WXOffice v2.0 — Vietnamese Installer, File Associations, Templates & WX Tools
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
  #define MyAppVersion "2.0.0"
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
ChangesAssociations=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel1=Chào mừng bạn đến với trình cài đặt {#MyAppName} v{#MyAppVersion}
WelcomeLabel2=Trình cài đặt này sẽ cài {#MyAppName} (Word, Excel, PowerPoint, PDF + WX Tools + Kho Mẫu Việt Nam) lên máy tính của bạn.%n%nTác giả: QuoccQuann • Zalo: 0773028365
FinishedHeadingLabel=Cài đặt {#MyAppName} hoàn tất!
FinishedLabel=Bạn đã có thể sử dụng {#MyAppName} hoàn toàn offline và miễn phí ngay bây giờ.

[Tasks]
Name: "desktopicon"; Description: "Tạo biểu tượng {#MyAppName} ngoài màn hình Desktop"; GroupDescription: "Tùy chọn tiện ích:"
Name: "assocfiles"; Description: "Đặt {#MyAppName} làm phần mềm mặc định mở file .docx, .xlsx, .pptx, .pdf"; GroupDescription: "Tùy chọn tiện ích:"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\branding\wxoffice.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\DesktopEditors.exe"; IconFilename: "{app}\wxoffice.ico"
Name: "{group}\Mẫu tài liệu Việt Nam"; Filename: "{app}\templates"
Name: "{group}\Gỡ cài đặt {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\DesktopEditors.exe"; IconFilename: "{app}\wxoffice.ico"; Tasks: desktopicon

[Registry]
; Real Qt QSettings key is HKCU\Software\WXOffice (username=QuoccQuann, langid=vi-VN, uitheme=theme-white, useai=false, autoupdatemode=none)
Root: HKCU; Subkey: "Software\WXOffice"; ValueType: string; ValueName: "locale"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice"; ValueType: string; ValueName: "titlebar"; ValueData: "custom"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice"; ValueType: string; ValueName: "UITheme"; ValueData: "theme-white"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice"; ValueType: string; ValueName: "autoUpdateMode"; ValueData: "none"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice"; ValueType: string; ValueName: "appdata"; ValueData: "@ByteArray(eyJ1c2VybmFtZSI6IlF1b2NjUXVhbm4iLCJsYW5naWQiOiJ2aS1WTiIsInVpdGhlbWUiOiJ0aGVtZS13aGl0ZSIsImVkaXRvcndpbmRvd21vZGUiOmZhbHNlLCJzcGVsbGNoZWNrZGV0ZWN0IjoiYXV0byIsInVzZWdwdSI6dHJ1ZSwidXNlYWkiOmZhbHNlLCJyZXN0YXJ0IjpmYWxzZSwiY291bnRyeSI6InZuIiwidWlzY2FsaW5nIjoiMCIsImF1dG91cGRhdGVtb2RlIjoibm9uZSJ9)"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "locale"; ValueData: "vi-VN"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\WXOffice\DesktopEditors"; ValueType: string; ValueName: "appdata"; ValueData: "@ByteArray(eyJ1c2VybmFtZSI6IlF1b2NjUXVhbm4iLCJsYW5naWQiOiJ2aS1WTiIsInVpdGhlbWUiOiJ0aGVtZS13aGl0ZSIsImVkaXRvcndpbmRvd21vZGUiOmZhbHNlLCJzcGVsbGNoZWNrZGV0ZWN0IjoiYXV0byIsInVzZWdwdSI6dHJ1ZSwidXNlYWkiOmZhbHNlLCJyZXN0YXJ0IjpmYWxzZSwiY291bnRyeSI6InZuIiwidWlzY2FsaW5nIjoiMCIsImF1dG91cGRhdGVtb2RlIjoibm9uZSJ9)"; Flags: uninsdeletevalue

; Optional HKCU File Associations (.docx, .xlsx, .pptx, .pdf) — works without Admin rights
Root: HKCU; Subkey: "Software\Classes\.docx"; ValueType: string; ValueName: ""; ValueData: "WXOffice.Document"; Flags: uninsdeletevalue; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\.xlsx"; ValueType: string; ValueName: ""; ValueData: "WXOffice.Document"; Flags: uninsdeletevalue; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\.pptx"; ValueType: string; ValueName: ""; ValueData: "WXOffice.Document"; Flags: uninsdeletevalue; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\.pdf"; ValueType: string; ValueName: ""; ValueData: "WXOffice.Document"; Flags: uninsdeletevalue; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\WXOffice.Document"; ValueType: string; ValueName: ""; ValueData: "Tài liệu {#MyAppName}"; Flags: uninsdeletekey; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\WXOffice.Document\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\wxoffice.ico,0"; Tasks: assocfiles
Root: HKCU; Subkey: "Software\Classes\WXOffice.Document\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\DesktopEditors.exe"" ""%1"""; Tasks: assocfiles

[Run]
Filename: "{app}\DesktopEditors.exe"; Description: "Mở {#MyAppName} ngay bây giờ"; Flags: nowait postinstall skipifsilent
