@echo off
if exist "index.html" (
    echo 🌐 Abriendo interfaz en el navegador...
    start index.html
) else (
    echo ❌ index.html no encontrado
    echo Por favor asegurate de tener el archivo index.html
    pause
)
