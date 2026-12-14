On Error Resume Next
Set fso = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")
base = fso.GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = base

pyw = base & "\venv\Scripts\pythonw.exe"
py  = base & "\venv\Scripts\python.exe"

If fso.FileExists(pyw) Then
  WshShell.Run """" & pyw & """ """ & base & "\main.py""", 0, False
ElseIf fso.FileExists(py) Then
  WshShell.Run """" & py & """ """ & base & "\main.py""", 0, False
Else
  ' Try pythonw from PATH
  WshShell.Run "pythonw """ & base & "\main.py""", 0, False
  If Err.Number <> 0 Then
    Err.Clear
    WshShell.Run "python """ & base & "\main.py""", 0, False
  End If
End If
