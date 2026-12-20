---
title: "Interacting with the system"
description: "This section covers the ways to interact with the operating system — file-system operations and calling external programs."
---

> This section covers the ways to interact with the operating system — file-system operations and calling external programs.

## File-system operations {#file-operations}

### Reading data from a file

### Writing data to a file

### Listing directory contents

### Deleting a file/directory

### Renaming a file/directory

## Calling external programs {#call-external}

To call an external program (start a system process), the `dbp:system` tag is used:

```
<dbp:system href="путь к исполняемому файлу" [parameters="параметры"]>
  ...
</dbp:system>
```

The required `href` parameter must contain the name of the executable file, for example `C:\WINDOWS\cmd.exe` (Windows) or `/usr/bin/mail` (Unix). If the full path to the file is not specified, the executable file is searched according to the rules adopted by the target operating system: in the directory from which the application was started, in the dbPager directory, in the system directories (Windows), and in the directories listed in the `PATH` environment variable.

The optional `parameters` parameter may contain command-line arguments passed to the executable file. If there are several parameters, they must be separated by a space. If any of the parameters contains a space, it must be enclosed in double quotes, for example:

```
<dbp:system href="cmd.exe" parameters='/C echo "hello, world!"'>
  ...
</dbp:system>
```

If the executable file is a script:

- On Windows, the name of the interpreter file must be specified as the executable file name — `cmd.exe` — and the path to the script must be given in the parameters as `/C <путь к .bat файлу>` (where the placeholder means the path to the .bat file).
- On POSIX-compatible systems (Linux, BSD), the script file must contain the path to the interpreter on its first line, for example `#!/usr/bin/perl` — in that case the script can be used as the executable file.
