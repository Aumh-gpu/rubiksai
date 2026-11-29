@echo off
rem Starts Rubiks (server + phone link) from this folder, whatever directory it is called from.
rem Each half is checked separately, so running this twice never makes duplicates,
rem and it repairs whichever half is down.
cd /d "%~dp0"

set "LOGDIR=%LOCALAPPDATA%\Rubiks"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"

rem ---- server ----
curl.exe -s -m 3 -o nul http://127.0.0.1:7575/api/health && goto :check_tunnel

rem Logs are overwritten each start, so they can never fill the disk.
start "Rubiks server" /min cmd /c "python server.py --lan > "%LOGDIR%\server.log" 2>&1"

for /l %%i in (1,1,30) do (
  curl.exe -s -m 2 -o nul http://127.0.0.1:7575/api/health && goto :check_tunnel
  timeout /t 2 /nobreak >nul
)
echo Server did not start. See "%LOGDIR%\server.log".
exit /b 1

rem ---- phone link ----
:check_tunnel
tasklist /fi "imagename eq cloudflared.exe" | find /i "cloudflared.exe" >nul && goto :show_link

rem Clear the old address first: a crashed tunnel leaves its file behind, and
rem publishing that stale link is worse than publishing none.
del /q "%LOGDIR%\tunnel_url.txt" 2>nul
start "Rubiks phone link" /min cmd /c "python rubiks_cli.py tunnel > "%LOGDIR%\tunnel.log" 2>&1"

rem The address changes every restart, so drop the current one on the Desktop.
:show_link
for /l %%i in (1,1,20) do (
  if exist "%LOGDIR%\tunnel_url.txt" goto :write_link
  timeout /t 2 /nobreak >nul
)
exit /b 0

:write_link
set "DESK=%USERPROFILE%\OneDrive\Desktop"
if not exist "%DESK%" set "DESK=%USERPROFILE%\Desktop"
set /p LINK=<"%LOGDIR%\tunnel_url.txt"
> "%DESK%\Rubiks phone link.url" echo [InternetShortcut]
>>"%DESK%\Rubiks phone link.url" echo URL=%LINK%
exit /b 0
