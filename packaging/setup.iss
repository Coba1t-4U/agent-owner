; 新型配电系统恢复智能体 · 安装包
; 编译：ISCC.exe packaging\setup.iss（需先运行 packaging\build.ps1 生成 dist）
#define AppName "新型配电系统恢复智能体"
#define AppShortName "RestoreAgent"
#define Dist "..\dist\RestoreAgent"
#define Llm "..\staging\llm"

[Setup]
AppId={{9C4E1A72-3B55-4E0F-9E21-7D6B2C4A8F13}
AppName={#AppName}
AppVersion=0.1.0
DefaultDirName={localappdata}\Programs\{#AppShortName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=release
OutputBaseFilename={#AppShortName}-0.1.0-win64
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
UninstallDisplayName={#AppName}

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; Flags: checkedonce

[Files]
Source: "{#Dist}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Llm}\engine\llama-server.exe"; DestDir: "{app}\llm\engine"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#Llm}\engine\*.dll"; DestDir: "{app}\llm\engine"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#Llm}\model\Qwen2.5-3B-Instruct-q4_k_m.gguf"; DestDir: "{app}\llm\model"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppShortName}.exe"
Name: "{group}\卸载 {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppShortName}.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppShortName}.exe"; Description: "立即启动"; Flags: nowait postinstall skipifsilent
