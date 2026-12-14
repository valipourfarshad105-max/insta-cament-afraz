; Inno Setup Script for Afraz Polymer Instagram Panel
; Build this after running build_exe.bat (requires Inno Setup 6)

#define MyAppName "پنل اینستاگرام افراز پلیمر"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Afraz Polymer"
#define MyAppExeName "AfrazPolymer_InstagramPanel.exe"
#define MyAppFolderName "AfrazPolymer_InstagramPanel"

[Setup]
AppId={{A7F3C8B2-6D4E-4F2A-9B1C-3D5E7F9A2C4B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppFolderName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
; Output installer file
OutputDir=installer_output
OutputBaseFilename=AfrazPolymer_InstagramPanel_Setup
SetupIconFile=assets\app_icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
; Windows 7+ compatible
MinVersion=6.1
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\AfrazPolymer_InstagramPanel\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
