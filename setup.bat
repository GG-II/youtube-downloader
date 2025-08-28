@echo off
REM YouTube Downloader - Instalación para Windows
REM Este script instala todas las dependencias necesarias en Windows

echo.
echo  =========================================
echo  🎬 YouTube Downloader - Windows Setup
echo  =========================================
echo.

REM Verificar si Python está instalado
echo 🐍 Verificando Python...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python encontrado:
    python --version
    set PYTHON_CMD=python
) else (
    echo ❌ Python no está instalado.
    echo.
    echo 📥 Por favor descarga e instala Python desde:
    echo    https://www.python.org/downloads/
    echo.
    echo ⚠️  IMPORTANTE: Marca la opción "Add Python to PATH" durante la instalación
    pause
    exit /b 1
)

REM Verificar pip
echo.
echo 📦 Verificando pip...
pip --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ pip encontrado:
    pip --version
) else (
    echo ❌ pip no está disponible
    echo Intenta reinstalar Python con la opción "Add to PATH"
    pause
    exit /b 1
)

REM Actualizar pip
echo.
echo 🔄 Actualizando pip...
python -m pip install --upgrade pip

REM Instalar dependencias
echo.
echo 📦 Instalando dependencias...
echo    - yt-dlp (descargador de videos)
echo    - flask (servidor web)
echo    - flask-cors (manejo de CORS)
echo    - mutagen (metadatos de audio avanzados)
echo.

pip install yt-dlp flask flask-cors mutagen

if %errorlevel% equ 0 (
    echo ✅ Dependencias instaladas correctamente
) else (
    echo ❌ Error al instalar dependencias
    echo.
    echo 🔧 Intenta ejecutar manualmente:
    echo    pip install yt-dlp flask flask-cors mutagen
    pause
    exit /b 1
)

REM Verificar FFmpeg
echo.
echo 🎵 Verificando FFmpeg...
ffmpeg -version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ FFmpeg encontrado
    ffmpeg -version | findstr "ffmpeg version"
) else (
    echo ⚠️  FFmpeg no encontrado
    echo.
    echo 📥 Para convertir audio a MP3, necesitas FFmpeg:
    echo    1. Descarga desde: https://www.gyan.dev/ffmpeg/builds/
    echo    2. Extrae el archivo ZIP
    echo    3. Agrega la carpeta 'bin' al PATH de Windows
    echo.
    echo 💡 FFmpeg es OPCIONAL - el descargador funcionará para video sin él
)

REM Crear carpetas
echo.
echo 📁 Creando carpetas...
if not exist "downloads" mkdir downloads
if not exist "temp" mkdir temp
echo ✅ Carpetas 'downloads' y 'temp' creadas

REM Crear script de inicio
echo.
echo 🚀 Creando script de inicio...
(
echo @echo off
echo echo.
echo echo 🎬 Iniciando YouTube Downloader Server...
echo echo ==========================================
echo echo.
echo.
echo REM Verificar que server.py existe
echo if not exist "server.py" ^(
echo     echo ❌ server.py no encontrado
echo     echo Por favor asegurate de tener el archivo server.py en este directorio
echo     pause
echo     exit /b 1
echo ^)
echo.
echo echo ✅ Iniciando servidor en http://localhost:5000
echo echo 🌐 Abre index.html en tu navegador para usar la interfaz
echo echo.
echo echo ⚠️  Presiona Ctrl+C para detener el servidor
echo echo.
echo.
echo python server.py
echo.
echo echo.
echo echo 👋 Servidor detenido
echo pause
) > start.bat

echo ✅ Script 'start.bat' creado

REM Crear script para abrir navegador
echo.
echo 🌐 Creando script para abrir interfaz...
(
echo @echo off
echo if exist "index.html" ^(
echo     echo 🌐 Abriendo interfaz en el navegador...
echo     start index.html
echo ^) else ^(
echo     echo ❌ index.html no encontrado
echo     echo Por favor asegurate de tener el archivo index.html
echo     pause
echo ^)
) > open-interface.bat

echo ✅ Script 'open-interface.bat' creado

REM Información final
echo.
echo  ==========================================
echo  🎯 ¡Instalación completada para Windows!
echo  ==========================================
echo.
echo 📋 Resumen:
echo    ✅ Python verificado
echo    ✅ Dependencias instaladas
if exist "ffmpeg" (
    echo    ✅ FFmpeg disponible
) else (
    echo    ⚠️  FFmpeg no instalado ^(opcional para audio^)
)
echo    ✅ Carpetas creadas
echo    ✅ Scripts de Windows creados
echo.
echo 🚀 Para usar el descargador:
echo    1. Asegurate de tener server.py e index.html en esta carpeta
echo    2. Ejecuta: start.bat
echo    3. Ejecuta: open-interface.bat ^(o abre index.html manualmente^)
echo.
echo 📂 Archivos creados:
echo    - start.bat          ^(inicia el servidor^)
echo    - open-interface.bat ^(abre la interfaz^)
echo    - downloads\         ^(carpeta para descargas^)
echo    - temp\              ^(archivos temporales^)
echo.
echo 📚 Archivos necesarios:
echo    - server.py ^(código del servidor Python^)
echo    - index.html ^(interfaz web^)
echo.
echo 🔗 URLs importantes:
echo    - Servidor: http://localhost:5000
echo    - Interfaz: Abre index.html en tu navegador
echo.
echo.
pause