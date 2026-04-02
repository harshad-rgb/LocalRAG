; Inno Setup 6 Script — Local RAG Installer
; Build with: iscc installer\setup.iss
; Output: installer\output\LocalRAG-Setup.exe

#define MyAppName "Local RAG"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Local RAG Project"
#define MyAppURL ""
#define MyAppExeName "LocalRAG.exe"

[Setup]
AppId={{7A3F2B1C-4D8E-4F9A-B2C3-1D5E6F7A8B9C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={localappdata}\LocalRAG
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
; Per-user install — no admin rights required
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=output
OutputBaseFilename=LocalRAG-Setup
SetupIconFile=assets\icon.ico
WizardSmallImageFile=assets\banner.bmp
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
DisableWelcomePage=no
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Visual C++ 2015-2022 Redistributable — installed silently, deleted after
Source: "vc_redist.x64.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall

; Main launcher executable (built by PyInstaller)
Source: "payload\LocalRAG.exe"; DestDir: "{app}"; Flags: ignoreversion

; Embedded Python 3.11
Source: "payload\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs

; Backend source
Source: "payload\app\*"; DestDir: "{app}\app"; Flags: ignoreversion recursesubdirs createallsubdirs

; BitNet model
Source: "payload\models\*"; DestDir: "{app}\models"; Flags: ignoreversion recursesubdirs createallsubdirs

; llama-server binaries
Source: "payload\bin\*"; DestDir: "{app}\bin"; Flags: ignoreversion recursesubdirs createallsubdirs

; Pre-cached HuggingFace embedding model
Source: "payload\models_cache\*"; DestDir: "{app}\models_cache"; Flags: ignoreversion recursesubdirs createallsubdirs

[Dirs]
; Writable directories (created on install, preserved on uninstall)
Name: "{app}\documents"
Name: "{app}\vector_db"

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; Install Visual C++ Redistributable silently first
Filename: "{tmp}\vc_redist.x64.exe"; Parameters: "/install /quiet /norestart"; StatusMsg: "Installing Visual C++ Runtime..."; Flags: waituntilterminated

Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Clean up runtime-created files on uninstall
Type: filesandordirs; Name: "{app}\vector_db"
Type: filesandordirs; Name: "{app}\documents"
Type: filesandordirs; Name: "{app}\__pycache__"
