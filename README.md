# YouTube Downloader Pro

Un descargador completo de YouTube con interfaz web moderna que permite descargar videos, audio y subtítulos con selección de calidad profesional.

## Características

- **Videos HD**: Descarga en múltiples calidades desde 360p hasta 4K (2160p)
- **Audio con metadatos**: MP3 con portada automática del thumbnail y metadatos completos
- **Subtítulos multiidioma**: Descarga subtítulos separados o incrustados en el video
- **Interfaz moderna**: Diseño responsive con progreso en tiempo real
- **Detección automática**: Reconoce todas las calidades y formatos disponibles
- **Archivos organizados**: Guardado permanente con nombres limpios

## Vista Previa

```
📺 YouTube Downloader Pro
├── Análisis automático de videos
├── Selección de calidad (360p-4K)
├── Audio MP3 con portada y metadatos
├── Subtítulos en múltiples idiomas
└── Interfaz web intuitiva
```

## Instalación Rápida

### Windows

1. **Descargar archivos**:
   ```cmd
   git clone https://github.com/tu-usuario/youtube-downloader-pro.git
   cd youtube-downloader-pro
   ```

2. **Ejecutar instalación automática**:
   ```cmd
   setup.bat
   ```

3. **Iniciar aplicación**:
   ```cmd
   start.bat
   ```

### Linux/Mac

1. **Clonar repositorio**:
   ```bash
   git clone https://github.com/tu-usuario/youtube-downloader-pro.git
   cd youtube-downloader-pro
   ```

2. **Instalar dependencias**:
   ```bash
   pip install yt-dlp flask flask-cors mutagen
   ```

3. **Ejecutar servidor**:
   ```bash
   python server.py
   ```

4. **Abrir interfaz**: Abre `index.html` en tu navegador

## Instalación Manual

### Requisitos

- **Python 3.7+**: [Descargar](https://python.org/downloads)
- **FFmpeg**: [Descargar](https://ffmpeg.org/download.html) (opcional para audio)

### Dependencias

```bash
pip install yt-dlp flask flask-cors mutagen
```

### Configuración

1. Crear estructura de carpetas:
   ```bash
   mkdir downloads temp
   ```

2. Ejecutar servidor:
   ```bash
   python server.py
   ```

3. Abrir `index.html` en el navegador

## Uso

### Descarga de Video
1. Pegar URL de YouTube
2. Hacer clic en "Analizar Video"
3. Seleccionar calidad deseada
4. Descargar

### Descarga de Audio
1. Seleccionar formato "Audio (MP3)"
2. Elegir calidad (128kbps, 192kbps, 320kbps)
3. Descargar con metadatos y portada automáticos

### Descarga de Subtítulos
1. Seleccionar formato "Subtítulos"
2. Elegir entre archivos separados o incrustados
3. Filtrar por automáticos/manuales
4. Seleccionar idiomas
5. Descargar

## Estructura del Proyecto

```
youtube-downloader-pro/
├── index.html              # Interfaz web frontend
├── server.py               # Servidor backend Python
├── setup.bat               # Instalador Windows
├── start.bat               # Iniciador Windows
├── downloads/              # Archivos descargados
├── temp/                   # Archivos temporales
└── README.md               # Este archivo
```

## Configuración Avanzada

### Variables de Entorno

```bash
export DOWNLOAD_FOLDER="./downloads"
export TEMP_FOLDER="./temp" 
export SERVER_PORT="5000"
```

### Personalización

Puedes modificar `server.py` para:
- Cambiar puerto del servidor
- Configurar carpetas de destino
- Ajustar límites de calidad
- Personalizar formatos de salida

## API Endpoints

El servidor backend expone:

- `GET /status` - Estado del servidor
- `POST /analyze` - Analizar video de YouTube
- `POST /download` - Descargar contenido

### Ejemplo de uso de API

```python
import requests

# Analizar video
response = requests.post('http://localhost:5000/analyze', 
    json={'url': 'https://youtube.com/watch?v=VIDEO_ID'})

# Descargar video
response = requests.post('http://localhost:5000/download',
    json={
        'url': 'https://youtube.com/watch?v=VIDEO_ID',
        'format': 'video',
        'quality': '1080p'
    })
```

## Solución de Problemas

### Error: "python no se reconoce"
**Solución**: Instalar Python y agregarlo al PATH del sistema

### Error: "FFmpeg no encontrado"
**Solución**: 
- Windows: Descargar desde [gyan.dev/ffmpeg](https://www.gyan.dev/ffmpeg/builds/)
- Linux: `sudo apt install ffmpeg`
- macOS: `brew install ffmpeg`

### Los videos se descargan solo en 360p
**Causa**: FFmpeg no instalado
**Solución**: Instalar FFmpeg para combinar formatos de alta calidad

### Archivos de audio sin metadatos
**Causa**: Mutagen no instalado
**Solución**: `pip install mutagen`

### Puerto 5000 ocupado
**Solución**: Cambiar puerto en `server.py` línea final

## Consideraciones Legales

Este software está destinado para uso personal y educativo. Los usuarios deben:

- Respetar los derechos de autor
- Cumplir con los términos de servicio de YouTube
- No redistribuir contenido protegido
- Usar responsablemente

## Tecnologías Utilizadas

- **Backend**: Python, Flask, yt-dlp
- **Frontend**: HTML5, CSS3, JavaScript ES6
- **Audio**: FFmpeg, mutagen
- **Subtítulos**: yt-dlp subtitle extraction

## Contribuir

### Reportar Issues
1. Verificar que el issue no exista
2. Incluir detalles del sistema operativo
3. Proporcionar logs de error
4. Describir pasos para reproducir

### Desarrollo

1. Fork del repositorio
2. Crear rama para tu feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -m 'Agregar nueva funcionalidad'`
4. Push a la rama: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

### Roadmap

- [ ] Soporte para listas de reproducción
- [ ] Descarga de canales completos
- [ ] Interfaz de línea de comandos
- [ ] Aplicación de escritorio con Electron
- [ ] Soporte para más plataformas de video
- [ ] Programación de descargas
- [ ] Conversión a otros formatos

## Licencia

MIT License - ver [LICENSE](LICENSE) para detalles

## Changelog

### v2.0.0 (2025)
- ✅ Soporte para subtítulos multiidioma
- ✅ Metadatos automáticos en MP3
- ✅ Interfaz mejorada con tres formatos
- ✅ Detección automática de calidades
- ✅ Portadas automáticas en audio

### v1.0.0 (2025)
- ✅ Descarga básica de video y audio
- ✅ Interfaz web moderna
- ✅ Múltiples calidades de video
- ✅ Servidor backend completo

## Soporte

- **Documentación**: [Wiki del proyecto](https://github.com/tu-usuario/youtube-downloader-pro/wiki)
- **Issues**: [GitHub Issues](https://github.com/tu-usuario/youtube-downloader-pro/issues)
- **Discusiones**: [GitHub Discussions](https://github.com/tu-usuario/youtube-downloader-pro/discussions)

## Agradecimientos

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Motor de descarga
- [FFmpeg](https://ffmpeg.org/) - Procesamiento de medios
- [Flask](https://flask.palletsprojects.com/) - Framework web
- [mutagen](https://mutagen.readthedocs.io/) - Metadatos de audio

---

**Desarrollado con ❤️ para la comunidad open source**

*Si encuentras útil este proyecto, considera darle una ⭐ en GitHub*
