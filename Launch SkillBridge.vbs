Set WshShell = CreateObject("WScript.Shell")
AppDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
PythonW = AppDir & "\.venv\Scripts\pythonw.exe"
If Not CreateObject("Scripting.FileSystemObject").FileExists(PythonW) Then
    PythonW = "pythonw.exe"
End If
WshShell.Run Chr(34) & PythonW & Chr(34) & " " & Chr(34) & AppDir & "\desktop_app.py" & Chr(34), 0, False
