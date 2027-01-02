[Setup]
AppId=JostJahn.CometTail
AppName=Comet Tail
AppPublisher=Jost Jahn
AppVersion=0.11.0
VersionInfoVersion=0.11.0.0
DefaultDirName={localappdata}\Programs\CometTail
PrivilegesRequired=lowest
SetupLogging=yes
CloseApplications=yes
RestartApplications=yes
OutputDir=release
OutputBaseFilename=CometTail-Setup
SetupIconFile=comet.ico
UninstallDisplayIcon={app}\CometTail.exe
Compression=lzma/fast
[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
[Tasks]
Name: "desktopicon"; Description: "Desktopverknüpfung erstellen"
[Files]
Source: "dist\CometTail\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "examples\swan*.json"; DestDir: "{app}\_internal\examples"; Flags: ignoreversion
Source: "examples\clear*.json"; DestDir: "{app}\_internal\examples"; Flags: ignoreversion
[Icons]
Name: "{autoprograms}\Comet Tail\Comet Tail"; Filename: "{app}\CometTail.exe"
Name: "{autoprograms}\Comet Tail\Hilfe"; Filename: "{app}\_internal\index.html"
Name: "{autodesktop}\Comet Tail"; Filename: "{app}\CometTail.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\CometTail.exe"; Description: "Comet Tail starten"; Flags: postinstall nowait skipifsilent unchecked

