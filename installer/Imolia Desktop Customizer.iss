; Installer for Imolia Desktop Customizer (Inno Setup 7).
; Packs the folder that PyInstaller made; see docs/RELEASING.md.
;
;   ISCC.exe /DAppVersion=2.0.0 "installer\Imolia Desktop Customizer.iss"
;
; Optional: /DBuildDir="C:\path\to\dist\Imolia Desktop Customizer" and /O"C:\output"

#ifndef AppVersion
  #error Give the version of src/config.py: /DAppVersion=x.y.z
#endif
#ifndef BuildDir
  #define BuildDir "..\dist\Imolia Desktop Customizer"
#endif
#define AppName "Imolia Desktop Customizer"
#define AppExe AppName + ".exe"
#define RepoUrl "https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool"

[Setup]
; Never change AppId: Windows uses it to recognize an earlier installation.
AppId={{6E0B7C52-3A8D-4F0E-9C41-5D2A7F8B1E36}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Imolia Media
AppPublisherURL=https://www.imoliamedia.be
AppSupportURL={#RepoUrl}/issues
AppUpdatesURL={#RepoUrl}/releases/latest
VersionInfoVersion={#AppVersion}
; For the current user only, so no administrator rights are needed.
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SetupIconFile=..\resources\icons\tray_icon.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
WizardStyle=modern dynamic
Compression=lzma2/ultra64
SolidCompression=yes
; The code below asks the user to quit the program instead.
CloseApplications=no
OutputDir=..\dist
OutputBaseFilename=Imolia.Desktop.Customizer.Setup.{#AppVersion}

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "nl"; MessagesFile: "compiler:Languages\Dutch.isl"

[Messages]
en.ConfirmUninstall=Do you want to remove %1?%n%nYour widgets, notes and settings are kept.
nl.ConfirmUninstall=Wil je %1 verwijderen?%n%nJe widgets, notities en instellingen blijven bewaard.

[CustomMessages]
en.StartWithWindows=Start automatically with Windows
nl.StartWithWindows=Automatisch starten met Windows
en.StillRunning=Imolia Desktop Customizer is still running.%n%nRight-click its icon next to the clock (perhaps behind the ^ arrow), choose Exit, and then click Retry.
nl.StillRunning=Imolia Desktop Customizer is nog actief.%n%nKlik met rechts op het pictogram naast de klok (misschien achter het pijltje ^), kies Afsluiten en klik daarna op Opnieuw.

[Tasks]
Name: "startup"; Description: "{cm:StartWithWindows}"
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[InstallDelete]
; Files of an older version must not stay behind next to the new ones.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#BuildDir}\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#BuildDir}\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\release\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
Name: "{userstartup}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: startup

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Python writes cache files here while the program is used.
Type: filesandordirs; Name: "{app}\_internal"

[Code]
{ Windows does not allow writing to a program file that is running. }
function ProgramIsRunning: Boolean;
var
  Path: String;
  Stream: TFileStream;
begin
  Result := False;
  Path := ExpandConstant('{app}\{#AppExe}');
  if not FileExists(Path) then
    Exit;
  try
    Stream := TFileStream.Create(Path, fmOpenReadWrite or fmShareExclusive);
    Stream.Free;
  except
    Result := True;
  end;
end;

function UserQuitsProgram: Boolean;
begin
  Result := True;
  while Result and ProgramIsRunning do
    Result := SuppressibleMsgBox(CustomMessage('StillRunning'), mbError, MB_RETRYCANCEL, IDCANCEL) = IDRETRY;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not UserQuitsProgram then
    Result := CustomMessage('StillRunning');
end;

function InitializeUninstall: Boolean;
begin
  Result := UserQuitsProgram;
end;
