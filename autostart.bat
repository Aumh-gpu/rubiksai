@echo off
rem Starts Rubiks (server + phone link) from this folder, whatever directory it is called from.
rem Each half is checked separately, so running this twice never makes duplicates,
rem and it repairs whichever half is down.
rem
rem Both halves run under pythonw, which has no console. That means no windows to
rem keep open, and nothing can kill them by sending Ctrl+C to some other terminal.
rem To stop Rubiks, run "Stop Rubiks.bat".
cd /d "%~dp0"

set "LOGDIR=%LOCALAPPDATA%\Rubiks"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
set "PYW=pythonw.exe"
where %PYW% >nul 2>&1 || set "PYW=python.exe"

rem ---- server ----
curl.exe -s -m 3 -o nul http://127.0.0.1:7575/api/health && goto :check_tunnel

rem Logs are overwritten each start, so they can never fill the disk.
start "" /b %PYW% server.py --lan > "%LOGDIR%\server.log" 2>&1

for /l %%i in (1,1,30) do (
  curl.exe -s -m 2 -o nul http://127.0.0.1:7575/api/health && goto :check_tunnel
  ping -n 3 127.0.0.1 >nul
)
echo Server did not start. See "%LOGDIR%\server.log".
exit /b 1

rem ---- phone link ----
rem rubiks_cli.py tunnel reconnects on its own and keeps the Desktop shortcut
rem ("Rubiks phone link") pointing at whatever address is live.
:check_tunnel
tasklist /fi "imagename eq cloudflared.exe" | find /i "cloudflared.exe" >nul && exit /b 0

rem Clear the old address first: a crashed tunnel leaves its file behind, and
rem publishing that stale link is worse than publishing none.
del /q "%LOGDIR%\tunnel_url.txt" 2>nul
start "" /b %PYW% rubiks_cli.py tunnel > "%LOGDIR%\tunnel.log" 2>&1
exit /b 0
