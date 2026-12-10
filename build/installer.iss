#ifndef AppVersion
  #define AppVersion "2.0.0"
#endif

[Setup]
AppId={{8D5357F0-A101-4E21-9A01-100000000001}
AppName=Widget Lanzador Suite IA Local
AppVersion={#AppVersion}
AppPublisher=Suite IA Local (@deybar)
AppPublisherURL=https://deybar.github.io/Suite-IA-Local/
DefaultDirName={localappdata}\SuiteIALocal\apps\WidgetLanzadorAppsIA
DefaultGroupName=Suite IA Local
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir={#OutputDir}
OutputBaseFilename=WidgetLanzadorAppsIA-Setup-{#AppVersion}
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el Escritorio"; GroupDescription: "Accesos directos:"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Lanzador Suite IA Local"; Filename: "{app}\WidgetLanzadorAppsIA.exe"
Name: "{group}\Desinstalar Lanzador Suite IA Local"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Suite IA Local"; Filename: "{app}\WidgetLanzadorAppsIA.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\WidgetLanzadorAppsIA.exe"; Description: "Ejecutar Widget Lanzador Suite IA Local"; Flags: nowait postinstall skipifsilent
