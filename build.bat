@echo off
echo === ChurchBook EXE 빌드 ===
echo.

echo [1/3] 의존성 설치...
pip install reportlab pyinstaller

echo.
echo [2/3] EXE 빌드 시작...
pyinstaller --onefile --windowed --name ChurchBook --add-data "frames;frames" main.py

echo.
echo [3/3] 빌드 완료!
echo 실행 파일: dist\ChurchBook.exe
echo.
pause
