#!/usr/bin/env python3
"""
YouTube Downloader Pro - Lanzador Automático
Inicia el servidor backend y abre la interfaz web automáticamente
"""

import os
import sys
import time
import subprocess
import webbrowser
import requests
import threading
from pathlib import Path

class YouTubeDownloaderLauncher:
    def __init__(self):
        self.server_port = 5000
        self.server_process = None
        self.script_dir = Path(__file__).parent.absolute()
        
    def print_banner(self):
        """Mostrar banner de inicio"""
        print("\n" + "="*50)
        print("🎬 YouTube Downloader Pro - Launcher")
        print("="*50)
        
    def check_requirements(self):
        """Verificar que todos los archivos necesarios existen"""
        print("\n🔍 Verificando archivos...")
        
        required_files = ['server.py', 'index.html']
        missing_files = []
        
        for file in required_files:
            file_path = self.script_dir / file
            if file_path.exists():
                print(f"✅ {file}")
            else:
                print(f"❌ {file}")
                missing_files.append(file)
        
        if missing_files:
            print(f"\n❌ ERROR: Archivos faltantes: {', '.join(missing_files)}")
            print("\nAsegúrate de tener estos archivos en la misma carpeta:")
            for file in required_files:
                print(f"  - {file}")
            input("\nPresiona Enter para continuar...")
            return False
            
        return True
    
    def check_python_dependencies(self):
        """Verificar dependencias de Python"""
        print("\n📦 Verificando dependencias...")
        
        required_packages = {
            'yt_dlp': 'yt-dlp',
            'flask': 'flask', 
            'flask_cors': 'flask-cors',
            'mutagen': 'mutagen'
        }
        
        missing_packages = []
        
        for module, package in required_packages.items():
            try:
                __import__(module)
                print(f"✅ {package}")
            except ImportError:
                print(f"❌ {package}")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n⚠️ Dependencias faltantes: {', '.join(missing_packages)}")
            install = input("¿Instalar automáticamente? (s/n): ").lower().strip()
            
            if install in ['s', 'si', 'y', 'yes']:
                print("\n📥 Instalando dependencias...")
                try:
                    subprocess.check_call([
                        sys.executable, '-m', 'pip', 'install'
                    ] + missing_packages)
                    print("✅ Dependencias instaladas correctamente")
                except subprocess.CalledProcessError:
                    print("❌ Error al instalar dependencias")
                    print("Intenta ejecutar manualmente:")
                    print(f"pip install {' '.join(missing_packages)}")
                    input("Presiona Enter para continuar...")
                    return False
            else:
                print("⚠️ Continuando sin instalar dependencias...")
                
        return True
    
    def create_directories(self):
        """Crear carpetas necesarias"""
        print("\n📁 Preparando carpetas...")
        
        directories = ['downloads', 'temp']
        for dir_name in directories:
            dir_path = self.script_dir / dir_name
            dir_path.mkdir(exist_ok=True)
            print(f"✅ {dir_name}/")
    
    def find_available_port(self):
        """Encontrar puerto disponible"""
        import socket
        
        for port in range(5000, 5010):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind(('localhost', port))
                    self.server_port = port
                    return port
                except OSError:
                    continue
        
        # Si no encontramos puerto disponible, usar 5000 por defecto
        self.server_port = 5000
        return 5000
    
    def start_server(self):
        """Iniciar servidor backend"""
        print(f"\n🚀 Iniciando servidor en puerto {self.server_port}...")
        
        try:
            # Cambiar al directorio del script
            os.chdir(self.script_dir)
            
            # Iniciar servidor
            self.server_process = subprocess.Popen(
                [sys.executable, 'server.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.script_dir,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            # Esperar a que el servidor inicie
            print("⏳ Esperando que el servidor inicie...")
            
            for attempt in range(15):  # 15 segundos máximo
                try:
                    response = requests.get(f'http://localhost:{self.server_port}/status', timeout=1)
                    if response.status_code == 200:
                        print("✅ Servidor iniciado correctamente")
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                print(f"   Intento {attempt + 1}/15...")
                time.sleep(1)
            
            # Si llegamos aquí, el servidor no inició
            print("❌ ERROR: No se pudo iniciar el servidor")
            
            # Mostrar errores si los hay
            if self.server_process.poll() is not None:
                stdout, stderr = self.server_process.communicate()
                if stderr:
                    print("Error del servidor:")
                    print(stderr.decode())
            
            return False
            
        except Exception as e:
            print(f"❌ ERROR al iniciar servidor: {e}")
            return False
    
    def open_interface(self):
        """Abrir interfaz web"""
        print("\n🌐 Abriendo interfaz web...")
        
        # Intentar abrir index.html directamente
        html_file = self.script_dir / 'index.html'
        try:
            webbrowser.open(f'file://{html_file.absolute()}')
            print("✅ Interfaz abierta en el navegador")
            return True
        except Exception as e:
            print(f"⚠️ No se pudo abrir automáticamente: {e}")
            print(f"Abre manualmente: file://{html_file.absolute()}")
            return False
    
    def show_running_info(self):
        """Mostrar información cuando esté funcionando"""
        print("\n" + "="*50)
        print("✅ ¡YouTube Downloader Pro está listo!")
        print("="*50)
        print(f"📍 Servidor: http://localhost:{self.server_port}")
        print(f"🌐 Interfaz: Abierta en tu navegador")
        print(f"📂 Descargas: {self.script_dir / 'downloads'}")
        print("\n💡 INSTRUCCIONES:")
        print("   1. La interfaz web se abrió automáticamente")
        print("   2. Pega una URL de YouTube")
        print("   3. Haz clic en 'Analizar Video'")
        print("   4. Selecciona formato y calidad") 
        print("   5. Descarga tu video o audio")
        print(f"\n📁 Los archivos se guardan en: {self.script_dir / 'downloads'}")
        print("\n⚠️  IMPORTANTE: NO cierres esta ventana")
        print("   El servidor necesita estar ejecutándose")
        print("\n🛑 Para detener: Presiona Ctrl+C")
    
    def monitor_server(self):
        """Monitorear el servidor y mostrar logs básicos"""
        print("\n📊 Servidor ejecutándose... (Ctrl+C para detener)")
        print("-" * 50)
        
        try:
            while True:
                # Verificar si el servidor sigue funcionando
                if self.server_process.poll() is not None:
                    print("❌ El servidor se detuvo inesperadamente")
                    break
                
                # Verificar conectividad
                try:
                    requests.get(f'http://localhost:{self.server_port}/status', timeout=1)
                except:
                    print("⚠️ Servidor no responde")
                
                time.sleep(5)  # Verificar cada 5 segundos
                
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo servidor...")
            self.cleanup()
    
    def cleanup(self):
        """Limpiar recursos al salir"""
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
                print("✅ Servidor detenido correctamente")
            except subprocess.TimeoutExpired:
                self.server_process.kill()
                print("🔥 Servidor forzado a detenerse")
            except Exception as e:
                print(f"⚠️ Error al detener servidor: {e}")
    
    def run(self):
        """Función principal del lanzador"""
        try:
            self.print_banner()
            
            if not self.check_requirements():
                return 1
            
            if not self.check_python_dependencies():
                return 1
                
            self.create_directories()
            self.find_available_port()
            
            if not self.start_server():
                return 1
            
            self.open_interface()
            self.show_running_info()
            self.monitor_server()
            
        except KeyboardInterrupt:
            print("\n👋 Saliendo...")
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
        finally:
            self.cleanup()
            
        print("\n👋 ¡Gracias por usar YouTube Downloader Pro!")
        input("Presiona Enter para salir...")
        return 0

if __name__ == "__main__":
    launcher = YouTubeDownloaderLauncher()
    exit_code = launcher.run()
    sys.exit(exit_code)