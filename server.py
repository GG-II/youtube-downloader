#!/usr/bin/env python3
"""
YouTube Downloader Backend Server
Servidor completo para descargar videos de YouTube con selección de calidad y subtítulos
"""

from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
import yt_dlp
import os
import tempfile
import json
import threading
import time
from datetime import datetime
import re
import subprocess

app = Flask(__name__)
CORS(app)  # Permite requests desde el frontend

# Configuración
DOWNLOAD_FOLDER = "downloads"
TEMP_FOLDER = "temp"

# Crear carpetas si no existen
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
os.makedirs(TEMP_FOLDER, exist_ok=True)

def check_ffmpeg():
    """Verifica si FFmpeg está disponible"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                               capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

# Verificar FFmpeg al iniciar
FFMPEG_AVAILABLE = check_ffmpeg()
if FFMPEG_AVAILABLE:
    print("✅ FFmpeg disponible - Se pueden combinar formatos de alta calidad")
else:
    print("⚠️ FFmpeg no encontrado - Solo formatos básicos disponibles")


class YouTubeDownloader:
    def __init__(self):
        self.progress_data = {}
    
    def clean_filename(self, filename):
        """Limpia el nombre del archivo para evitar problemas"""
        # Eliminar caracteres problemáticos
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # Limitar longitud
        if len(filename) > 200:
            filename = filename[:200]
        return filename.strip()
    
    def progress_hook(self, d, download_id):
        """Hook para rastrear el progreso de descarga"""
        if d['status'] == 'downloading':
            try:
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                
                if total > 0:
                    percentage = (downloaded / total) * 100
                    speed = d.get('speed', 0)
                    eta = d.get('eta', 0)
                    
                    self.progress_data[download_id] = {
                        'status': 'downloading',
                        'percentage': round(percentage, 1),
                        'downloaded': downloaded,
                        'total': total,
                        'speed': speed,
                        'eta': eta
                    }
                    
            except Exception as e:
                print(f"Error en progress_hook: {e}")
                
        elif d['status'] == 'finished':
            self.progress_data[download_id] = {
                'status': 'finished',
                'percentage': 100,
                'filename': d['filename']
            }
    
    def get_video_info(self, url):
        """Obtiene información detallada del video"""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'format': 'best',
            'listformats': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                print(f"Formatos disponibles para {info.get('title', 'video')}: {len(info.get('formats', []))}")
                
                # Procesar formatos disponibles
                video_formats = []
                audio_formats = []
                subtitles_info = []
                
                # Procesar subtítulos disponibles
                subtitles = info.get('subtitles', {})
                auto_subtitles = info.get('automatic_captions', {})
                
                # Combinar subtítulos manuales y automáticos
                all_subs = {}
                
                # Agregar subtítulos manuales
                for lang, subs in subtitles.items():
                    if subs:
                        all_subs[lang] = {
                            'code': lang,
                            'name': self.get_language_name(lang),
                            'auto': False,
                            'formats': subs
                        }
                
                # Agregar subtítulos automáticos
                for lang, subs in auto_subtitles.items():
                    if subs:
                        if lang in all_subs:
                            all_subs[lang]['has_auto'] = True
                        else:
                            all_subs[lang] = {
                                'code': lang,
                                'name': self.get_language_name(lang),
                                'auto': True,
                                'formats': subs
                            }
                
                # Convertir a lista ordenada
                for lang_code, sub_info in sorted(all_subs.items()):
                    subtitles_info.append(sub_info)
                
                print(f"Subtítulos encontrados: {len(subtitles_info)} idiomas")
                
                if 'formats' in info and info['formats']:
                    # Diccionario para almacenar el mejor formato de cada calidad
                    video_format_dict = {}
                    
                    for fmt in info['formats']:
                        height = fmt.get('height')
                        vcodec = fmt.get('vcodec', 'none')
                        acodec = fmt.get('acodec', 'none')
                        ext = fmt.get('ext', '')
                        tbr = fmt.get('tbr', 0)
                        
                        # Solo formatos de video con altura definida
                        if height is not None and vcodec != 'none':
                            quality = f"{height}p"
                            
                            # Preferir formatos con audio incluido, luego por bitrate
                            score = 0
                            if acodec != 'none':
                                score += 1000  # Bonus por tener audio
                            if ext in ['mp4', 'webm']:
                                score += 100   # Bonus por formato preferido
                            score += tbr or 0  # Agregar bitrate
                            
                            # Guardar si es mejor que el anterior
                            if quality not in video_format_dict or score > video_format_dict[quality]['score']:
                                video_format_dict[quality] = {
                                    'quality': quality,
                                    'format': 'mp4',
                                    'size': self.estimate_file_size(fmt.get('filesize') or fmt.get('filesize_approx'), info.get('duration', 300)),
                                    'fps': fmt.get('fps', 30),
                                    'format_id': fmt['format_id'],
                                    'score': score,
                                    'has_audio': acodec != 'none',
                                    'ext': ext
                                }
                    
                    # Convertir a lista y ordenar por resolución
                    video_formats = list(video_format_dict.values())
                    video_formats.sort(key=lambda x: int(x['quality'][:-1]), reverse=True)
                    
                    # Remover el campo score que era solo interno
                    for fmt in video_formats:
                        fmt.pop('score', None)
                    
                    print(f"Calidades de video encontradas: {[f['quality'] for f in video_formats]}")
                    
                    # Si no encontramos formatos, agregar algunos básicos
                    if not video_formats:
                        print("No se encontraron formatos específicos, agregando formatos básicos")
                        video_formats = [
                            {'quality': '1080p', 'format': 'mp4', 'size': '~150MB', 'fps': 30, 'format_id': 'best[height<=1080]'},
                            {'quality': '720p', 'format': 'mp4', 'size': '~100MB', 'fps': 30, 'format_id': 'best[height<=720]'},
                            {'quality': '480p', 'format': 'mp4', 'size': '~60MB', 'fps': 30, 'format_id': 'best[height<=480]'},
                            {'quality': '360p', 'format': 'mp4', 'size': '~40MB', 'fps': 30, 'format_id': 'best[height<=360]'},
                        ]
                
                # Formatos de audio estándar
                duration = info.get('duration', 300)
                audio_formats = [
                    {'quality': '320kbps', 'format': 'mp3', 'size': self.estimate_audio_size(duration, 320)},
                    {'quality': '192kbps', 'format': 'mp3', 'size': self.estimate_audio_size(duration, 192)},
                    {'quality': '128kbps', 'format': 'mp3', 'size': self.estimate_audio_size(duration, 128)}
                ]
                
                # Formatear duración
                if duration:
                    minutes, seconds = divmod(duration, 60)
                    hours, minutes = divmod(minutes, 60)
                    if hours > 0:
                        duration_str = f"{hours}:{minutes:02d}:{seconds:02d}"
                    else:
                        duration_str = f"{minutes}:{seconds:02d}"
                else:
                    duration_str = "Desconocida"
                
                # Formatear vistas
                view_count = info.get('view_count', 0)
                if view_count:
                    if view_count >= 1000000:
                        views_str = f"{view_count/1000000:.1f}M visualizaciones"
                    elif view_count >= 1000:
                        views_str = f"{view_count/1000:.1f}K visualizaciones"
                    else:
                        views_str = f"{view_count:,} visualizaciones"
                else:
                    views_str = "Vistas desconocidas"
                
                return {
                    'success': True,
                    'id': info.get('id', ''),
                    'title': info.get('title', 'Título desconocido'),
                    'channel': info.get('uploader', info.get('channel', 'Canal desconocido')),
                    'duration': duration_str,
                    'views': views_str,
                    'upload_date': info.get('upload_date', '20240101'),
                    'thumbnail': info.get('thumbnail', ''),
                    'description': info.get('description', ''),
                    'formats': {
                        'video': video_formats,
                        'audio': audio_formats
                    },
                    'subtitles': subtitles_info
                }
                
        except Exception as e:
            print(f"Error en get_video_info: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f"Error al obtener información del video: {str(e)}"
            }

    def get_language_name(self, lang_code):
        """Obtiene el nombre del idioma a partir del código"""
        language_names = {
            'en': 'English',
            'es': 'Español',
            'fr': 'Français',
            'de': 'Deutsch',
            'it': 'Italiano',
            'pt': 'Português',
            'ru': 'Русский',
            'ja': '日本語',
            'ko': '한국어',
            'zh': '中文',
            'ar': 'العربية',
            'hi': 'हिन्दी',
            'tr': 'Türkçe',
            'nl': 'Nederlands',
            'sv': 'Svenska',
            'da': 'Dansk',
            'no': 'Norsk',
            'fi': 'Suomi',
            'pl': 'Polski',
            'cs': 'Čeština',
            'hu': 'Magyar',
            'ro': 'Română',
            'uk': 'Українська',
            'bg': 'Български',
            'hr': 'Hrvatski',
            'sk': 'Slovenčina',
            'sl': 'Slovenščina',
            'et': 'Eesti',
            'lv': 'Latviešu',
            'lt': 'Lietuvių',
            'mt': 'Malti',
            'ga': 'Gaeilge',
            'cy': 'Cymraeg',
            'eu': 'Euskera',
            'ca': 'Català',
            'gl': 'Galego'
        }
        
        # Extraer código base (ej: 'es-ES' -> 'es')
        base_code = lang_code.split('-')[0].split('_')[0].lower()
        
        return language_names.get(base_code, lang_code.upper())

    def download_video(self, url, format_type, quality, download_id):
        """Descarga el video con la calidad especificada"""
        try:
            # Crear nombre de archivo limpio
            temp_template = os.path.join(TEMP_FOLDER, f'{download_id}_%(title)s.%(ext)s')
            
            # Configuración base
            ydl_opts = {
                'outtmpl': temp_template,
                'progress_hooks': [lambda d: self.progress_hook(d, download_id)],
                'no_warnings': True,
                'ignoreerrors': False,
            }
            
            if format_type == 'audio':
                # Configuración para audio - descargar mejor audio y convertir a MP3 con metadatos
                bitrate = quality.replace('kbps', '')
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'writethumbnail': True,  # Descargar thumbnail
                    'writeinfojson': True,   # Descargar metadatos
                    'postprocessors': [
                        {
                            'key': 'FFmpegExtractAudio',
                            'preferredcodec': 'mp3',
                            'preferredquality': bitrate,
                        },
                        {
                            'key': 'FFmpegMetadata',  # Agregar metadatos básicos
                        },
                        {
                            'key': 'EmbedThumbnail',  # Incrustar thumbnail como portada
                        }
                    ],
                    'postprocessor_args': [
                        '-ar', '44100',  # Sample rate
                    ],
                })
            else:
                # Configuración para video - NUEVA LÓGICA MEJORADA
                height = quality.replace('p', '')
                height_int = int(height)
                
                if height_int > 360 and FFMPEG_AVAILABLE:
                    # Para calidades altas con FFmpeg: combinar video+audio manualmente
                    print(f"Descargando video en {quality} (requiere combinar audio+video)")
                    
                    format_selectors = [
                        f'bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]',
                        f'bestvideo[height<={height}]+bestaudio[ext=m4a]', 
                        f'bestvideo[height<={height}]+bestaudio',
                        f'best[height<={height}]',
                        'best'
                    ]
                    
                    # Configurar postprocesador para combinar
                    ydl_opts['postprocessors'] = [{
                        'key': 'FFmpegVideoConvertor',
                        'preferedformat': 'mp4',
                    }]
                    
                elif height_int > 360 and not FFMPEG_AVAILABLE:
                    # Sin FFmpeg, intentar encontrar formatos combinados o avisar
                    print(f"⚠️ Solicitado {quality} pero FFmpeg no disponible. Buscando formatos combinados...")
                    
                    format_selectors = [
                        f'best[height<={height}][ext=mp4]',
                        f'best[height<={height}]',
                        'best[ext=mp4]',
                        'best'
                    ]
                    
                else:
                    # Para 360p y menores, usar formato simple
                    format_selectors = [
                        f'best[height<={height}][ext=mp4]',
                        f'best[height<={height}]',
                        'best'
                    ]
                
                ydl_opts['format'] = '/'.join(format_selectors)
            
            print(f"Iniciando descarga con formato: {ydl_opts.get('format', 'default')}")
            
            # Descargar
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Buscar archivo descargado
            downloaded_files = []
            video_info_data = None
            
            for filename in os.listdir(TEMP_FOLDER):
                if filename.startswith(download_id):
                    filepath = os.path.join(TEMP_FOLDER, filename)
                    
                    # Guardar info del video si existe
                    if filename.endswith('.info.json'):
                        try:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                video_info_data = json.load(f)
                        except:
                            pass
                        continue
                    
                    if os.path.isfile(filepath) and os.path.getsize(filepath) > 1000:  # Al menos 1KB
                        downloaded_files.append((filepath, filename, os.path.getsize(filepath)))
            
            if downloaded_files:
                # Tomar el archivo más grande (probablemente el correcto)
                filepath, filename, filesize = max(downloaded_files, key=lambda x: x[2])
                
                # Si es audio MP3, agregar metadatos y portada
                if format_type == 'audio' and filename.endswith('.mp3') and video_info_data:
                    print("Agregando metadatos y portada al archivo MP3...")
                    self.add_mp3_metadata(filepath, video_info_data)
                
                print(f"Descarga completada: {filename} ({filesize} bytes)")
                
                return {
                    'success': True,
                    'filepath': filepath,
                    'filename': filename,
                    'filesize': filesize
                }
            else:
                # Verificar si hay archivos parciales o temporales
                print(f"No se encontraron archivos descargados para {download_id}")
                print("Archivos en temp folder:", os.listdir(TEMP_FOLDER))
                
                return {
                    'success': False,
                    'error': 'La descarga se completó pero no se encontró el archivo final. Puede que el video no esté disponible en la calidad solicitada.'
                }
            
        except Exception as e:
            print(f"Error durante descarga: {e}")
            # Limpiar archivos parciales si hay error
            try:
                for filename in os.listdir(TEMP_FOLDER):
                    if filename.startswith(download_id):
                        os.remove(os.path.join(TEMP_FOLDER, filename))
            except:
                pass
                
            return {
                'success': False,
                'error': f"Error durante la descarga: {str(e)}"
            }

    def download_subtitles(self, url, subtitle_languages, subtitle_format, download_id):
        """Descarga subtítulos en los idiomas especificados"""
        try:
            # Crear nombre de archivo limpio
            temp_template = os.path.join(TEMP_FOLDER, f'{download_id}_%(title)s')
            
            # Configuración base para subtítulos
            ydl_opts = {
                'skip_download': True,  # No descargar video/audio
                'writesubtitles': True,  # Descargar subtítulos manuales
                'writeautomaticsub': True,  # Descargar subtítulos automáticos
                'subtitleslangs': subtitle_languages,  # Idiomas específicos
                'subtitlesformat': 'srt/best',  # Formato preferido
                'outtmpl': temp_template,
                'no_warnings': True,
            }
            
            # Si queremos subtítulos incrustados, necesitamos descargar el video también
            if subtitle_format == 'embedded':
                ydl_opts['skip_download'] = False
                ydl_opts['format'] = 'best[height<=720]'  # Calidad media para video con subs
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegEmbedSubtitle',
                }]
                ydl_opts['outtmpl'] = os.path.join(TEMP_FOLDER, f'{download_id}_%(title)s.%(ext)s')
            
            print(f"Descargando subtítulos en idiomas: {subtitle_languages}")
            print(f"Formato: {'Incrustados en video' if subtitle_format == 'embedded' else 'Archivos separados'}")
            
            # Descargar
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Buscar archivos descargados
            downloaded_files = []
            subtitle_files = []
            
            for filename in os.listdir(TEMP_FOLDER):
                if filename.startswith(download_id):
                    filepath = os.path.join(TEMP_FOLDER, filename)
                    
                    if os.path.isfile(filepath) and os.path.getsize(filepath) > 100:  # Al menos 100 bytes
                        if filename.endswith(('.srt', '.vtt', '.ass')):
                            subtitle_files.append((filepath, filename, os.path.getsize(filepath)))
                        elif subtitle_format == 'embedded' and filename.endswith(('.mp4', '.mkv')):
                            downloaded_files.append((filepath, filename, os.path.getsize(filepath)))
            
            if subtitle_format == 'embedded' and downloaded_files:
                # Video con subtítulos incrustados
                filepath, filename, filesize = max(downloaded_files, key=lambda x: x[2])
                print(f"Video con subtítulos incrustados: {filename} ({filesize} bytes)")
                
                return {
                    'success': True,
                    'filepath': filepath,
                    'filename': filename,
                    'filesize': filesize,
                    'type': 'embedded_video'
                }
            
            elif subtitle_format == 'separate' and subtitle_files:
                # Archivos de subtítulos separados
                print(f"Archivos de subtítulos descargados: {len(subtitle_files)}")
                
                # Si hay múltiples archivos, crear un ZIP
                if len(subtitle_files) > 1:
                    import zipfile
                    
                    zip_filename = f"{download_id}_subtitles.zip"
                    zip_filepath = os.path.join(TEMP_FOLDER, zip_filename)
                    
                    with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for filepath, filename, _ in subtitle_files:
                            # Usar solo el nombre del archivo sin el ID de descarga
                            clean_name = filename.replace(f'{download_id}_', '')
                            zipf.write(filepath, clean_name)
                    
                    # Limpiar archivos individuales
                    for filepath, _, _ in subtitle_files:
                        try:
                            os.remove(filepath)
                        except:
                            pass
                    
                    return {
                        'success': True,
                        'filepath': zip_filepath,
                        'filename': zip_filename,
                        'filesize': os.path.getsize(zip_filepath),
                        'type': 'subtitle_zip',
                        'subtitle_count': len(subtitle_files)
                    }
                
                else:
                    # Solo un archivo de subtítulo
                    filepath, filename, filesize = subtitle_files[0]
                    return {
                        'success': True,
                        'filepath': filepath,
                        'filename': filename,
                        'filesize': filesize,
                        'type': 'single_subtitle'
                    }
            
            else:
                print("No se encontraron archivos de subtítulos")
                return {
                    'success': False,
                    'error': 'No se encontraron subtítulos en los idiomas solicitados. Es posible que no estén disponibles para este video.'
                }
            
        except Exception as e:
            print(f"Error descargando subtítulos: {e}")
            import traceback
            traceback.print_exc()
            
            # Limpiar archivos parciales
            try:
                for filename in os.listdir(TEMP_FOLDER):
                    if filename.startswith(download_id):
                        os.remove(os.path.join(TEMP_FOLDER, filename))
            except:
                pass
                
            return {
                'success': False,
                'error': f"Error descargando subtítulos: {str(e)}"
            }

    def add_mp3_metadata(self, mp3_file, video_info):
        """Agregar metadatos específicos al archivo MP3"""
        try:
            # Intentar usar mutagen para metadatos más avanzados
            try:
                from mutagen.id3 import ID3, TIT2, TPE1, TALB, TDRC, APIC, TRCK, TPE2
                from mutagen.mp3 import MP3
                import urllib.request
                
                # Cargar archivo MP3
                audio = MP3(mp3_file, ID3=ID3)
                if audio.tags is None:
                    audio.add_tags()
                
                # Metadatos básicos
                audio.tags.add(TIT2(encoding=3, text=video_info.get('title', '')))  # Título
                audio.tags.add(TPE1(encoding=3, text=video_info.get('uploader', '')))  # Artista
                audio.tags.add(TPE2(encoding=3, text=video_info.get('uploader', '')))  # Artista del álbum
                audio.tags.add(TALB(encoding=3, text='YouTube'))  # Álbum
                
                # Fecha
                upload_date = video_info.get('upload_date', '')
                if upload_date and len(upload_date) >= 4:
                    year = upload_date[:4]
                    audio.tags.add(TDRC(encoding=3, text=year))
                
                # Descargar y agregar thumbnail
                thumbnail_url = video_info.get('thumbnail')
                if thumbnail_url:
                    try:
                        print(f"Descargando thumbnail: {thumbnail_url}")
                        with urllib.request.urlopen(thumbnail_url) as response:
                            image_data = response.read()
                        
                        # Determinar tipo MIME
                        if thumbnail_url.endswith('.jpg') or 'jpg' in thumbnail_url:
                            mime_type = 'image/jpeg'
                        elif thumbnail_url.endswith('.png') or 'png' in thumbnail_url:
                            mime_type = 'image/png'
                        else:
                            mime_type = 'image/jpeg'  # Default
                        
                        # Agregar como portada
                        audio.tags.add(
                            APIC(
                                encoding=3,
                                mime=mime_type,
                                type=3,  # Cover (front)
                                desc='Cover',
                                data=image_data
                            )
                        )
                        print("✅ Thumbnail agregada como portada")
                        
                    except Exception as e:
                        print(f"⚠️ No se pudo agregar thumbnail: {e}")
                
                # Guardar cambios
                audio.save()
                print("✅ Metadatos agregados exitosamente")
                return True
                
            except ImportError:
                print("⚠️ Mutagen no instalado, usando FFmpeg para metadatos básicos")
                return self.add_metadata_with_ffmpeg(mp3_file, video_info)
                
        except Exception as e:
            print(f"⚠️ Error agregando metadatos: {e}")
            return False
    
    def add_metadata_with_ffmpeg(self, mp3_file, video_info):
        """Agregar metadatos usando FFmpeg como fallback"""
        try:
            import subprocess
            import urllib.request
            
            # Descargar thumbnail temporalmente
            thumbnail_path = None
            thumbnail_url = video_info.get('thumbnail')
            if thumbnail_url:
                try:
                    thumbnail_path = mp3_file.replace('.mp3', '.jpg')
                    urllib.request.urlretrieve(thumbnail_url, thumbnail_path)
                except Exception as e:
                    print(f"No se pudo descargar thumbnail: {e}")
            
            # Crear archivo temporal con metadatos
            temp_file = mp3_file.replace('.mp3', '_temp.mp3')
            
            cmd = ['ffmpeg', '-i', mp3_file]
            
            # Agregar thumbnail si está disponible
            if thumbnail_path and os.path.exists(thumbnail_path):
                cmd.extend(['-i', thumbnail_path])
                cmd.extend(['-map', '0:a', '-map', '1:v'])
                cmd.extend(['-c:a', 'copy', '-c:v', 'mjpeg'])
                cmd.extend(['-disposition:v', 'attached_pic'])
            else:
                cmd.extend(['-c:a', 'copy'])
            
            # Metadatos
            cmd.extend([
                '-metadata', f'title={video_info.get("title", "")}',
                '-metadata', f'artist={video_info.get("uploader", "")}',
                '-metadata', f'album=YouTube',
                '-metadata', f'albumartist={video_info.get("uploader", "")}',
            ])
            
            upload_date = video_info.get('upload_date', '')
            if upload_date and len(upload_date) >= 4:
                cmd.extend(['-metadata', f'date={upload_date[:4]}'])
            
            cmd.extend(['-y', temp_file])
            
            # Ejecutar comando
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Reemplazar archivo original
                os.replace(temp_file, mp3_file)
                print("✅ Metadatos agregados con FFmpeg")
                
                # Limpiar thumbnail temporal
                if thumbnail_path and os.path.exists(thumbnail_path):
                    os.remove(thumbnail_path)
                
                return True
            else:
                print(f"Error en FFmpeg: {result.stderr}")
                # Limpiar archivos temporales
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                if thumbnail_path and os.path.exists(thumbnail_path):
                    os.remove(thumbnail_path)
                return False
                
        except Exception as e:
            print(f"Error con FFmpeg: {e}")
            return False

    def estimate_file_size(self, filesize, duration):
        """Estima el tamaño del archivo"""
        if filesize:
            return f"~{round(filesize/1024/1024)}MB"
        elif duration:
            return f"~{round(duration * 0.5)}MB"
        else:
            return "Tamaño desconocido"
    
    def estimate_audio_size(self, duration, bitrate):
        """Estima el tamaño del archivo de audio"""
        if duration and bitrate:
            size_mb = (bitrate * duration) / 8 / 1024
            return f"~{round(size_mb)}MB"
        return "~5MB"


# Instancia global del descargador
downloader = YouTubeDownloader()


@app.route('/status', methods=['GET'])
def status():
    """Verifica que el servidor esté funcionando"""
    return jsonify({
        'status': 'online',
        'message': 'YouTube Downloader Server está funcionando',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/analyze', methods=['POST'])
def analyze_video():
    """Analiza un video de YouTube y devuelve su información"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'success': False, 'error': 'URL es requerida'}), 400
        
        # Validar URL de YouTube
        youtube_regex = r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
        if not re.match(youtube_regex, url):
            return jsonify({'success': False, 'error': 'URL de YouTube no válida'}), 400
        
        # Obtener información del video
        result = downloader.get_video_info(url)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/download', methods=['POST'])
def download_video():
    """Inicia la descarga de un video, audio o subtítulos"""
    try:
        data = request.get_json()
        url = data.get('url')
        format_type = data.get('format', 'video')
        quality = data.get('quality', '720p')
        
        # Parámetros específicos para subtítulos
        subtitle_format = data.get('subtitle_format', 'separate')
        subtitle_languages = data.get('subtitle_languages', [])
        
        if not url:
            return jsonify({'success': False, 'error': 'URL es requerida'}), 400
        
        # Validar URL de YouTube
        youtube_regex = r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
        if not re.match(youtube_regex, url):
            return jsonify({'success': False, 'error': 'URL de YouTube no válida'}), 400
        
        # Validar parámetros de subtítulos
        if format_type == 'subtitles':
            if not subtitle_languages:
                return jsonify({'success': False, 'error': 'Debe seleccionar al menos un idioma de subtítulos'}), 400
            print(f"Descarga de subtítulos: {subtitle_format} - idiomas: {subtitle_languages}")
        else:
            print(f"Iniciando descarga: {format_type} - {quality}")
        
        # Generar ID único para esta descarga
        download_id = f"download_{int(time.time())}_{hash(url) % 10000}"
        
        # Realizar descarga según el tipo
        if format_type == 'subtitles':
            result = downloader.download_subtitles(url, subtitle_languages, subtitle_format, download_id)
        else:
            result = downloader.download_video(url, format_type, quality, download_id)
        
        if result['success']:
            temp_filepath = result['filepath']
            filename = result['filename']
            filesize = result.get('filesize', 0)
            
            print(f"Archivo descargado: {filename} ({filesize} bytes)")
            
            # Crear nombre final limpio
            if format_type == 'subtitles':
                if result.get('type') == 'subtitle_zip':
                    clean_title = f"Subtitles_{result.get('subtitle_count', 1)}_languages.zip"
                elif result.get('type') == 'embedded_video':
                    clean_title = re.sub(r'[^\w\s-]', '', filename.replace(f'{download_id}_', ''))
                    if not clean_title.endswith('.mp4'):
                        clean_title = clean_title.rsplit('.', 1)[0] + '_with_subtitles.mp4'
                else:
                    clean_title = re.sub(r'[^\w\s-]', '', filename.replace(f'{download_id}_', ''))
            else:
                clean_title = re.sub(r'[^\w\s-]', '', filename.replace(f'{download_id}_', ''))
                extension = 'mp3' if format_type == 'audio' else 'mp4'
                if not clean_title.endswith(f'.{extension}'):
                    clean_title = clean_title.rsplit('.', 1)[0] + f'.{extension}'
            
            # Mover archivo a carpeta downloads con nombre limpio
            final_filepath = os.path.join(DOWNLOAD_FOLDER, clean_title)
            
            # Si ya existe, agregar número
            counter = 1
            base_name = clean_title.rsplit('.', 1)[0]
            extension = clean_title.rsplit('.', 1)[-1] if '.' in clean_title else ''
            while os.path.exists(final_filepath):
                if extension:
                    clean_title = f"{base_name}_{counter}.{extension}"
                else:
                    clean_title = f"{base_name}_{counter}"
                final_filepath = os.path.join(DOWNLOAD_FOLDER, clean_title)
                counter += 1
            
            try:
                # Copiar archivo
                import shutil
                shutil.copy2(temp_filepath, final_filepath)
                print(f"Archivo guardado en: {final_filepath}")
                
                # Eliminar archivo temporal
                try:
                    os.remove(temp_filepath)
                    print("Archivo temporal eliminado")
                except Exception as e:
                    print(f"No se pudo eliminar archivo temporal: {e}")
                
                # Mensaje específico según el tipo de descarga
                if format_type == 'subtitles':
                    if result.get('type') == 'subtitle_zip':
                        message = f'Subtítulos descargados: {result.get("subtitle_count", 1)} idiomas en archivo ZIP'
                    elif result.get('type') == 'embedded_video':
                        message = f'Video con subtítulos incrustados descargado: {clean_title}'
                    else:
                        message = f'Subtítulos descargados: {clean_title}'
                else:
                    message = f'Descarga completada: {clean_title}'
                
                return jsonify({
                    'success': True,
                    'message': message,
                    'filename': clean_title,
                    'filepath': final_filepath,
                    'filesize': filesize,
                    'download_folder': os.path.abspath(DOWNLOAD_FOLDER),
                    'type': result.get('type', format_type)
                })
                
            except Exception as e:
                print(f"Error al mover archivo: {e}")
                return jsonify({
                    'success': False, 
                    'error': f'Error al guardar archivo: {str(e)}'
                }), 500
        else:
            print(f"Error en descarga: {result['error']}")
            return jsonify({'success': False, 'error': result['error']}), 400
            
    except Exception as e:
        print(f"Error general en descarga: {e}")
        return jsonify({'success': False, 'error': f'Error del servidor: {str(e)}'}), 500


# Ruta de información sobre el servidor
@app.route('/', methods=['GET'])
def home():
    """Página de inicio con información del servidor"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>YouTube Downloader Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { background: white; padding: 30px; border-radius: 10px; max-width: 600px; margin: 0 auto; }
            h1 { color: #333; }
            .status { background: #d4edda; padding: 15px; border-radius: 5px; border-left: 4px solid #28a745; }
            .endpoint { background: #f8f9fa; padding: 10px; margin: 10px 0; border-radius: 5px; font-family: monospace; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>YouTube Downloader Server</h1>
            <div class="status">
                Servidor funcionando correctamente
            </div>
            <h2>Endpoints disponibles:</h2>
            <div class="endpoint">GET /status - Verificar estado del servidor</div>
            <div class="endpoint">POST /analyze - Analizar video de YouTube</div>
            <div class="endpoint">POST /download - Descargar video/audio/subtítulos</div>
            
            <p><strong>Nota:</strong> Este servidor debe ejecutarse junto con el frontend HTML.</p>
            <p><strong>Puerto:</strong> 5000</p>
        </div>
    </body>
    </html>
    """
    return html


def cleanup_temp_files():
    """Limpia archivos temporales antiguos"""
    try:
        for filename in os.listdir(TEMP_FOLDER):
            filepath = os.path.join(TEMP_FOLDER, filename)
            if os.path.isfile(filepath):
                file_age = time.time() - os.path.getctime(filepath)
                if file_age > 3600:  # 1 hora
                    os.remove(filepath)
                    print(f"Archivo temporal eliminado: {filename}")
    except Exception as e:
        print(f"Error al limpiar archivos temporales: {e}")


if __name__ == '__main__':
    print("Iniciando YouTube Downloader Server...")
    print("Carpeta de descargas:", os.path.abspath(DOWNLOAD_FOLDER))
    print("Carpeta temporal:", os.path.abspath(TEMP_FOLDER))
    
    # Limpiar archivos temporales
    cleanup_temp_files()
    
    print("Servidor disponible en: http://localhost:5000")
    print("Abre el archivo HTML en tu navegador para usar la interfaz")
    print("\nPresiona Ctrl+C para detener el servidor")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario")
        cleanup_temp_files()
    except Exception as e:
        print(f"Error al iniciar el servidor: {e}")