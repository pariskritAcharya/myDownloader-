[Setup]
AppName=MyDownloader
AppVersion=1.0
DefaultDirName={localappdata}\MyDownloader
DefaultGroupName=MyDownloader
OutputDir=installer_output
OutputBaseFilename=MyDownloader-Setup
SetupIconFile=icon.ico
Compression=zip
SolidCompression=no
PrivilegesRequired=lowest

[Files]
Source: "dist\MyDownloader.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "ffmpeg.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\MyDownloader"; Filename: "{app}\MyDownloader.exe"
Name: "{autodesktop}\MyDownloader"; Filename: "{app}\MyDownloader.exe"; IconFilename: "{app}\icon.ico"

[Run]
Filename: "{app}\MyDownloader.exe"; Description: "Launch MyDownloader"; Flags: nowait postinstall skipifsilent