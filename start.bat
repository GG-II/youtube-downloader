@echo off
echo.
echo 🎬 Iniciando YouTube Downloader Server...
echo ==========================================
echo.

REM Verificar que server.py existe
if not exist "server.py" (
    echo ❌ server.py no encontrado
    echo Por favor asegurate de tener el archivo server.py en este directorio
    pause
    exit /b 1
)

echo ✅ Iniciando servidor en http://localhost:5000
echo 🌐 Abre index.html en tu navegador para usar la interfaz
echo.
echo ⚠️  Presiona Ctrl+C para detener el servidor
echo.

python server.py

echo.
echo 👋 Servidor detenido
pause
