# 📋 Bitácora de Desarrollo y Hoja de Ruta (Roadmap)
## Proyecto: Lanzador Flotante de Acceso Rápido (Suite de IA Local)

Esta bitácora establece el estado actual del proyecto, el diagnóstico de arquitectura, las deudas técnicas detectadas, el plan de trabajo estructurado por fases y el registro histórico de cambios.

---

## 🧭 1. Visión y Diagnóstico Actual (v1.0.0)

El proyecto funciona como un **orquestador visual e IPC (Inter-Process Communication)** para una suite de 3 herramientas de Inteligencia Artificial que operan de forma local, offline y desatendida en Windows.

### Fortalezas Actuales
- **Diseño flotante ultra-ligero y minimalista:** Se oculta en el margen de pantalla (34 px de ancho) y no interrumpe el flujo de trabajo.
- **IPC basado en sockets locales de Qt (`QLocalSocket`):** No requiere puertos TCP de red abiertos ni configuraciones de firewall.
- **Control estricto de Instancia Única:** Evita instancias duplicadas del lanzador y de cada aplicación de la suite.
- **Arranque 100% silencioso:** Uso de scripts VBScript (`iniciar.vbs`) para evitar consolas CMD parpadeantes en Windows.
- **Persistencia de configuración:** Almacena lado de pantalla (`dock_side`) y posición vertical (`pos_y`) en `config.json`.

---

## 🔍 2. Deudas Técnicas y Oportunidades de Mejora

| ID | Área | Descripción de la Oportunidad / Deuda | Prioridad |
|---|---|---|---|
| **DT-01** | **Configuración** | Lista de aplicaciones acoplada en `launcher_window.py`. Externalizada a `apps.json` con resolución dinámica de carpetas (`1_*` y legacy `08_*..10_*`). | **RESUELTO (v1.2.0)** |
| **DT-02** | **Ciclo de Vida** | Faltaba menú para cerrar o enfocar apps y prevención de doble clic rápido al arrancar. Añadido menú contextual (*Traer al frente*, *Detener aplicación* vía señal `QUIT`, *Abrir carpeta*) y estado `⏳` de arranque. | **RESUELTO (v1.2.0)** |
| **DT-03** | **Estabilidad IPC** | Sondeo de estado usando `QLocalSocket` en hilos secundarios causaba `RuntimeError` al cerrar. Reemplazado en Windows por llamada nativa `WaitNamedPipeW` vía `ctypes`. | **RESUELTO (v1.2.0)** |
| **DT-03** | **Atajos Globales** | Atajo global nativo en Windows (`RegisterHotKey` + `QAbstractNativeEventFilter` en `hotkey_utils.py`) configurable desde bandeja (`Ctrl+Alt+Space`, `Ctrl+Alt+L`, `Ctrl+Shift+Space`). | **RESUELTO (v1.5.0 / Issue #1)** |
| **DT-04** | **Resiliencia Venv** | Las rutas al entorno virtual están prefijadas a `C:\Users\%USERNAME%\.audio_translator_venv`. Debe formalizarse una detección más flexible y portable. | **Media** |
| **DT-05** | **Monitor de Recursos** | No se visualiza el consumo de memoria RAM o VRAM de las apps de IA activas en tiempo real. | **Baja** |
| **DT-06** | **Animaciones Suaves** | Las transiciones de expansión/plegado son instantáneas mediante `hide()` y `show()`; incorporar `QPropertyAnimation` mejoraría la fluidez visual. | **Baja** |

---

## 🗺️ 3. Plan de Trabajo y Fases de Evolución

```mermaid
flowchart LR
    Fase1["Fase 1: Estabilización y Modularidad"] --> Fase2["Fase 2: UX, Hotkeys y Temas"]
    Fase2 --> Fase3["Fase 3: Gestión de Ciclo de Vida"]
    Fase3 --> Fase4["Fase 4: Telemetría y Ecosistema"]
```

### 🔹 Fase 1: Estabilización, Versionado y Modularidad (Completada)
- [x] Auditoría integral y estandarización estructural de las 4 herramientas de la Macro-Suite (`08_TraductorLocal`, `09_TraductorAudio`, `10_Asistente-de-reunion`, `12_Lanzador-Apps-IA`).
- [x] Versionado unificado en Git bajo rama principal `main` con `.gitignore` profesional y repositorios limpios.
- [x] Documentación exhaustiva técnica y de arquitectura en carpetas `doc/` en cada uno de los 4 proyectos.
- [x] Bitácoras de desarrollo `BITACORA.md` con deudas técnicas, roadmap e historial semántico en cada aplicación.
- [x] Formalización de dependencias en `requirements.txt` y entorno virtual unificado (`.audio_translator_venv`).
- [x] **Hito Asistente de Reunión (`10_Asistente-de-reunion`):**
  - Auditoría completa de rendimiento y latencia.
  - Modo cápsula **HUD Zen** ultra-compacto (52 px) con onda reactiva de 5 barras según volumen de voz.
  - Ocultación del scroll continuo de texto para eliminar distracción visual y carga gráfica.
  - Grabación de audio raw en streaming a `.wav` (16 kHz mono) con consumo cero de RAM.
  - Sincronización milimétrica audio-texto con formato dual estructurado: Markdown (`.md`) con Frontmatter YAML y Timeline JSON (`.json`) para reproductor interactivo futuro.
- [x] Estandarización de canales IPC (`QLocalServer` / `QLocalSocket`) con prefijo `*_SingleInstance_2026`.
- [x] Extraer la lista de aplicaciones hacia un archivo de configuración desacoplado (`apps.json`), permitiendo añadir nuevas utilidades sin tocar código Python.
- [x] Verificación de existencia de las carpetas de las aplicaciones hermanas con fallbacks visuales elegantes si alguna app no está instalada.

### 🔹 Fase 2: Experiencia de Usuario y Atajos Globales
- [x] Soporte para Atajo de Teclado Global en Windows (`Ctrl+Alt+Space`, `Ctrl+Alt+L`, `Ctrl+Shift+Space`) para abrir/plegar el panel flotante.
- [ ] Animación fluida de deslizamiento (*slide-in / slide-out*) mediante `QPropertyAnimation` al abrir y cerrar la solapa.
- [ ] Selector visual de temas en la interfaz (Dark Carbon, Slate Minimal, OLED Black).
- [ ] Opción de opacidad regulable para el panel desplegado.

### 🔹 Fase 3: Gestión Integral del Ciclo de Vida y Ecosistema de Grabaciones
- [ ] Menú contextual con clic derecho sobre cada tarjeta de aplicación:
  - Traer al frente / Enfocar.
  - Reiniciar aplicación.
  - Detener / Cerrar aplicación de forma limpia (vía señal por socket o terminación controlada).
  - Abrir carpeta contenedora en el explorador de Windows.
- [ ] Extensión del protocolo tri-format (`.wav` + `.md` + `.json`) a `09_TraductorAudio` y `08_TraductorLocal`.
- [ ] Prototipo del Frontend / Visor Intérprete Unificado (Web o Desktop) para explorar sesiones pasadas, reproducir audio con click-to-seek sobre el texto y exportar minutas.
- [x] Opción en el footer y bandeja: "Cerrar todas las apps IA activas" vía señal IPC `QUIT`.

### 🔹 Fase 4: Telemetría Local y Métricas
- [ ] Detección sutil de uso de memoria (RAM / GPU) de las apps activas mediante `psutil` (opcional).
- [ ] Notificaciones toast no intrusivas cuando una aplicación de IA finalice una tarea pesada (ej. minuta de reunión lista).

---

## 📝 4. Registro Histórico de Cambios (Changelog)

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y versionado semántico.

### [2.0.1] - 2026-12-11
#### Mejorado
- **Empaquetado Windows endurecido:** Añadidos metadatos `VERSIONINFO`, bandera `--noupx`, validación `--check-imports` en GitHub Actions y archivo `LICENSE` (MIT).

### [2.0.0-dev] - 2026-12-10
#### Añadido (Empaquetado Windows y Producción)
- **Soporte Modo Congelado `.exe` (`launcher_window.py`, `main.py`, `apps.json`):** Resolución segura de datos en `%LOCALAPPDATA%\SuiteIALocal\WidgetLanzadorAppsIA`, descubrimiento automático de binarios `.exe` instalados en `%LOCALAPPDATA%\SuiteIALocal\apps\`, bandera CLI `--version` y acceso directo al Gestor/Instalador desde la bandeja.
- **Pipeline de Compilación y GitHub Releases (`build/build_windows.py`, `build/installer.iss`, `.github/workflows/release-windows.yml`):** Generación reproducible de `WidgetLanzadorAppsIA-win64-portable.zip`, instalador individual sin permisos de Administrador (`WidgetLanzadorAppsIA-Setup-<ver>.exe`) y `SHA256SUMS.txt` en `windows-latest`.

### [1.5.0] - 2026-12-10
#### Añadido (Issue #1 — Atajo Global Nativo y Cierre Global de Suite)
- **Atajo Global Nativo de Windows (`hotkey_utils.py`, `launcher_window.py`, `main.py`):** Implementación sin dependencias externas mediante Win32 `RegisterHotKey` + `QAbstractNativeEventFilter` con presets configurables desde bandeja (`Ctrl+Alt+Space`, `Ctrl+Alt+L`, `Ctrl+Shift+Space`, `Desactivado`) para desplegar o plegar el panel (`toggle_panel_from_hotkey`).
- **Botón "Cerrar IA" y Acción Global en Bandeja (`launcher_window.py`, `main.py`):** Nuevo helper `stop_all_apps()` y popover no bloqueante `StopAllConfirmPopup` en el pie del panel para detener limpiamente todas las aplicaciones activas mediante señales IPC `QUIT`.
- **Registro Opcional del Visor de Sesiones (`apps.json`, `launcher_window.py`):** Tarjeta opcional `visor_sesiones` visible automáticamente cuando `Suite-IA-Local/viewer` está disponible en el entorno (`tests/test_hotkey_and_stop_all.py`).

### [1.4.0] - 2026-12-10
#### Añadido / Mejorado
- **Estado de Grabación y Tiempo en Vivo Multi-App (`launcher_window.py`):** Lectura no intrusiva del estado publicado en `%LOCALAPPDATA%\SuiteIALocal\status_<app_id>.json` (`read_app_runtime_status`) compatible con **Asistente de Reunión**, **Traductor de Audio** (`● REC MM:SS` / `⏸ MM:SS` / `⏳ Procesando`) y **Traductor Local** (`active` / `⏸ Pausado`). Refresco cada `1 s` cuando está expandido y `2.5 s` al plegarse.
- **Integración Discreta con Modo Incógnito:** La solapa colapsada se mantiene 100% discreta sin delatar grabaciones activas; al expandir el panel y hacer clic en la tarjeta activa, se restaura la aplicación desde modo incógnito mediante señal `ACTIVATE`.
- **Seguridad y Limpieza Documental (`scripts/security_precommit_check.py`, `.gitignore`, `doc/`):** Reglas pre-commit reforzadas para bloquear glosarios personales y rutas locales sanitizadas en la documentación técnica.

### [1.3.0] - 2026-12-02
#### Añadido / Mejorado
- **Anclaje Multi-Monitor Real (`launcher_window.py`, `window_utils.py`):** Persistencia de `screen_name` en `config.json` y resolución dinámica `_get_target_screen()`, permitiendo arrastrar y anclar la pestaña flotante en el borde izquierdo o derecho de cualquier monitor conectado (incluyendo pantallas secundarias con coordenadas negativas) con rescate automático al desconectar un monitor.
- **Iconos Vectoriales Minimalistas en Trazos (`icons.py`) e Icono de Escritorio (`suite_ia.ico`):** Sustitución de emojis por iconos vectoriales 2× DPI (`zap`, `translate`, `subtitles`, `mic`, doble chevron `collapse_right`/`collapse_left`, `swap` y `close`) y creación de acceso directo **Suite IA Local** en el Escritorio de Windows.

#### Corregido
- **Parpadeo en Barra de Tareas entre Escritorios Virtuales (`launcher_window.py`, `window_utils.py`):** Añadida bandera `Qt.WindowType.Tool` (`WS_EX_TOOLWINDOW`) para visibilidad nativa en todos los escritorios virtuales de Windows 10/11 sin icono duplicado ni movimiento reiterativo en la barra de tareas.
- **Resolución de Carpeta de `AsistenteDeReunion` (`apps.json`, `launcher_window.py`):** Añadidos `"TraductorLocal"`, `"TraductorAudio"` y `"AsistenteDeReunion"` a `folder_candidates`, pasando 6/6 pruebas de `tests/test_launcher.py`.

### [1.2.0] - 2026-11-20
#### Añadido / Mejorado
- **Catálogo Dinámico `apps.json`:** Carga desacoplada de aplicaciones mediante `load_apps_config()` y `_resolve_app_dir()`, soportando tanto la nueva nomenclatura (`1_TraductorLocal`, `2_TraductorAudio`, `3_Asistente-de-reunion`) como rutas legacy (`08_*`, `09_*`, `10_*`) y futuras herramientas.
- **Lanzamiento Directo sin Bloqueos de Google Drive (`subprocess.Popen`):** Ejecución directa mediante `pythonw.exe` / `python.exe` del entorno `.audio_translator_venv` sin depender exclusivamente de `iniciar.vbs`, más indicador visual de arranque `⏳` para evitar lanzamientos duplicados en frío.
- **Gestión Completa de Ciclo de Vida (Menú Contextual):** Clic derecho sobre cada tarjeta permite *Traer al frente / Enfocar*, *Detener aplicación* (señal IPC `QUIT`) y *Abrir carpeta*.

#### Corregido
- **Sondeo Seguro de Named Pipes (`WaitNamedPipeW`):** Sustituido el uso de `QLocalSocket` en hilos trabajadores dentro de `check_socket_status()` por `ctypes.windll.kernel32.WaitNamedPipeW`, eliminando errores `RuntimeError: wrapped C/C++ object of type QLocalSocket has been deleted` durante el cierre de la aplicación o de las pruebas.
- **Limpieza de Instancias Residuales:** Validación contra procesos antiguos que retenían el pipe `LanzadorSuiteIA_SingleInstance_2026` tras migrar de carpeta a `C:\dev\08_MiniToolsAI`.

### [1.1.0] - 2026-11-19
#### Añadido / Mejorado
- **Visualizador Flotante Ultra-Compacto:** Rediseño del disparador flotante a un tamaño minimalista de **20x20 px** con el icono `⚡` ajustado (eliminado el texto vertical y el bloque grande de 100px).
- **Semi-opacidad Dinámica:** En reposo se muestra semi-opaco (opacidad al 72%), subiendo automáticamente al 100% al pasar el cursor o durante el arrastre para no estorbar el contenido de pantalla.
- **Movimiento Libre con Ratón:** Arrastre continuo y fluido en tiempo real en coordenadas X e Y con el ratón por toda la pantalla.
- **Auto-Snap a Bordes de Pantalla:** Al soltar el icono con el ratón, se acopla magnéticamente al borde más cercano (izquierdo o derecho) a la altura exacta deseada y persiste la posición en `config.json`.
- **Alineación Inteligente del Panel:** Al expandirse, el panel se despliega centrado verticalmente respecto a la posición del icono flotante.
- **Atajo Escape:** Posibilidad de colapsar rápidamente el panel presionando la tecla `Esc`.

### [1.0.0] - 2026-11-19
#### Añadido
- Repositorio Git inicial para versionado y trazabilidad del proyecto.
- Archivo `.gitignore` para entornos Python, archivos temporales y logs.
- Archivo `requirements.txt` con especificación de versión para PyQt6.
- Carpeta `doc/` con suite completa de documentación técnica y operativa:
  - `01_proposito_y_vision.md`
  - `02_gestion_de_apps_e_ipc.md`
  - `03_guia_de_uso.md`
  - `04_dependencias_y_entorno.md`
  - `05_utilidades_y_herramientas.md`
- Bitácora de desarrollo `BITACORA.md` con diagnóstico, deudas técnicas y hoja de ruta.
- Funcionalidad base del lanzador flotante con solapa retraíble, arrastre vertical, detección de estado mediante `QLocalSocket` y lanzadores silenciosos VBScript.
