@echo off
REM Build canon.dll with the MSVC BuildTools cl.exe found on this host.
call "C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d C:\Users\user\shop4\data\theattempt-1204\c_interop
cl /nologo /O2 /LD /Fe:canon.dll canon.c
echo BUILD_EXIT=%ERRORLEVEL%
