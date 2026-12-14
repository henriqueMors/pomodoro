@echo off
REM Gera dist\PomodoroFocus.exe  (rode de dentro da pasta do projeto)
REM A pasta assets inteira (icone + todos os .wav) vai junto dentro do .exe
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name PomodoroFocus ^
    --icon assets\pomodoro.ico ^
    --add-data "assets;assets" ^
    app.py
echo.
echo Pronto! O executavel esta em: dist\PomodoroFocus.exe
pause
