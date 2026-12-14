@echo off
REM Gera dist\PomodoroFocus.exe  (rode de dentro da pasta do projeto)
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name PomodoroFocus ^
    --icon assets\pomodoro.ico ^
    --add-data "assets\pomodoro.ico;assets" ^
    --add-data "assets\alarme.wav;assets" ^
    app.py
echo.
echo Pronto! O executavel esta em: dist\PomodoroFocus.exe
pause
