#!/bin/bash

# YouTube Downloader - Script de instalación automática
# Este script instala todas las dependencias necesarias

echo "🎬 YouTube Downloader - Instalación Automática"
echo "================================================"

# Detectar el sistema operativo
OS="unknown"
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
fi

echo "🖥️  Sistema operativo detectado: $OS"

# Función para verificar si un comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Verificar Python
echo ""
echo "🐍 Verificando Python..."
if command_exists python3; then
    PYTHON_CMD="python3"
    echo "✅ Python3 encontrado: $(python3 --version)"
elif command_exists python; then
    PYTHON_VERSION=$(python --version 2>&1)
    if [[ $PYTHON_VERSION == *"Python 3"* ]]; then
        PYTHON_CMD="python"
        echo "✅ Python encontrado: $PYTHON_VERSION"
    else
        echo "❌ Se requiere Python 3. Versión encontrada: $PYTHON_VERSION"
        exit 1
    fi
else
    echo "❌ Python no está instalado."
    echo "Por favor instala Python 3 desde: https://www.python.org/downloads/"
    exit 1
fi

# Verificar pip
echo ""
echo "📦 Verificando pip..."
if command_exists pip3; then
    PIP_CMD="pip3"
    echo "✅ pip3 encontrado"
elif command_exists pip; then
    PIP_CMD="pip"
    echo "✅ pip encontrado"
else
    echo "❌ pip no está instalado."
    echo "Instalando pip..."
    if [[ $OS == "linux" ]]; then
        sudo apt-get update && sudo apt-get install python3-pip
    elif [[ $OS == "macos" ]]; then
        echo "Instala pip usando: curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py && python3 get-pip.py"
        exit 1
    fi
fi

# Instalar dependencias de Python
echo ""
echo "📦 Instalando dependencias de Python..."
echo "   - yt-dlp (descargador de videos)"
echo "   - flask (servidor web)"
echo "   - flask-cors (manejo de CORS)"

$PIP_CMD install yt-dlp flask flask-cors

if [ $? -eq 0 ]; then
    echo "✅ Dependencias de Python instaladas correctamente"
else
    echo "❌ Error al instalar dependencias de Python"
    echo "Intenta ejecutar manualmente: $PIP_CMD install yt-dlp flask flask-cors"
    exit 1
fi

# Verificar/Instalar FFmpeg
echo ""
echo "🎵 Verificando FFmpeg..."
if command_exists ffmpeg; then
    echo "✅ FFmpeg encontrado: $(ffmpeg -version | head -n 1)"
else
    echo "⚠️  FFmpeg no encontrado. Es necesario para convertir audio a MP3."
    echo ""
    if [[ $OS == "linux" ]]; then
        echo "Para instalar FFmpeg en Linux Ubuntu/Debian:"
        echo "sudo apt update && sudo apt install ffmpeg"
    elif [[ $OS == "macos" ]]; then
        echo "Para instalar FFmpeg en macOS:"
        echo "brew install ffmpeg"
    elif [[ $OS == "windows" ]]; then
        echo "Para instalar FFmpeg en Windows:"
        echo "1. Descarga desde: https://ffmpeg.org/download.html"
        echo "2. Extrae los archivos y agrega a PATH"
    fi
    echo ""
    echo "FFmpeg es OPCIONAL - el descargador funcionará para video sin él"
fi

# Crear estructura de carpetas
echo ""
echo "📁 Creando estructura de carpetas..."
mkdir -p downloads temp

# Crear archivo de servidor si no existe
if [ ! -f "server.py" ]; then
    echo ""
    echo "📄 Creando archivo server.py..."
    echo "Por favor copia el código del servidor Python en un archivo llamado 'server.py'"
fi

# Crear archivo HTML si no existe
if [ ! -f "index.html" ]; then
    echo ""
    echo "🌐 Creando archivo index.html..."
    echo "Por favor copia el código HTML en un archivo llamado 'index.html'"
fi

# Script de inicio
echo ""
echo "🚀 Creando script de inicio..."
cat > start.sh << 'EOF'
#!/bin/bash
echo "🎬 Iniciando YouTube Downloader..."
echo ""
echo "🔧 Verificando dependencias..."

if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
    echo "❌ Python no encontrado"
    exit 1
fi

if [[ -f "server.py" ]]; then
    echo "✅ server.py encontrado"
else
    echo "❌ server.py no encontrado"
    echo "Por favor asegúrate de tener el archivo server.py en este directorio"
    exit 1
fi

echo "🌐 Iniciando servidor..."
echo "📂 El servidor estará disponible en: http://localhost:5000"
echo "🔗 Abre index.html en tu navegador para usar la interfaz"
echo ""
echo "⚠️  Presiona Ctrl+C para detener el servidor"
echo ""

if command -v python3 >/dev/null 2>&1; then
    python3 server.py
else
    python server.py
fi
EOF

chmod +x start.sh

echo ""
echo "🎯 ¡Instalación completada!"
echo ""
echo "📋 Resumen:"
echo "   ✅ Python verificado"
echo "   ✅ Dependencias instaladas (yt-dlp, flask, flask-cors)"
if command_exists ffmpeg; then
    echo "   ✅ FFmpeg disponible"
else
    echo "   ⚠️  FFmpeg no instalado (opcional para audio)"
fi
echo "   ✅ Carpetas creadas (downloads, temp)"
echo "   ✅ Script de inicio creado (start.sh)"
echo ""
echo "🚀 Para usar el descargador:"
echo "   1. Asegúrate de tener server.py e index.html en este directorio"
echo "   2. Ejecuta: ./start.sh"
echo "   3. Abre index.html en tu navegador"
echo ""
echo "📚 Archivos necesarios:"
echo "   - server.py (código del servidor backend)"
echo "   - index.html (interfaz web frontend)"
echo ""
echo "🔗 URLs útiles:"
echo "   - Servidor: http://localhost:5000"
echo "   - Documentación yt-dlp: https://github.com/yt-dlp/yt-dlp"
echo ""

if [[ $OS == "windows" ]]; then
    echo "💡 En Windows, ejecuta: python server.py en lugar de ./start.sh"
fi
