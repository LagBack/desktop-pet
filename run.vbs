Set shell = CreateObject("WScript.Shell")
Set files = CreateObject("Scripting.FileSystemObject")

scriptPath = files.BuildPath(files.GetParentFolderName(WScript.ScriptFullName), "main.py")
command = "pyw """ & scriptPath & """"

shell.CurrentDirectory = files.GetParentFolderName(WScript.ScriptFullName)
shell.Run command, 0, False
