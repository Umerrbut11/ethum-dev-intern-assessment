@echo off
rem Demo for Task 4. Start the server first:  python -m uvicorn main:app --port 8001
set URL=http://127.0.0.1:8001

echo --- 1. send the event
curl.exe -s -X POST %URL%/events -H "Content-Type: application/json" --data "@%~dp0event.json"
echo.
echo --- 2. send the same event again (should say duplicate)
curl.exe -s -X POST %URL%/events -H "Content-Type: application/json" --data "@%~dp0event.json"
echo.
echo --- waiting 5 seconds for the worker to forward it...
rem ping waits about 5 seconds (works even where "timeout" does not)
ping -n 6 127.0.0.1 >nul
echo --- 3. the event (status and attempts)
curl.exe -s %URL%/events/evt_123
echo.
echo --- 4. stats
curl.exe -s %URL%/stats
echo.
