# NeoGeo Player · Multijugador 1 vs 1

Emulador de **Neo Geo** para Android con el núcleo **FBNeo** (libretro), un frontend nativo propio en C y **partidas 1 contra 1 entre dos teléfonos por Wi-Fi o Bluetooth**, sin internet ni servidores.

Hecho para **Android Studio Flamingo 2022.2.1** (AGP 8.0.2, Gradle 8.0, JDK 17) · `compileSdk 33` · `minSdk 21` · ABIs `arm64-v8a` y `armeabi-v7a`.

---

## Descargas

| Archivo | Descripción | Enlace |
|---|---|---|
| **KOF-MULTIJUGADOR.apk** | App lista para instalar en Android (necesitas instalarla en **los dos** teléfonos para jugar 1 vs 1). | [Descargar APK](https://drive.google.com/file/d/1zxO0l7J4ddWWssapq14xzfaoSdvP3GlJ/view?usp=sharing) |
| **NeoGeoKOF_multijugador_corregido_v2.zip** | Proyecto completo de Android Studio con el código fuente. | [Descargar proyecto](https://drive.google.com/file/d/1N1yjY1xWLi-Z9l51HX5ZGPsY3sZ5zODE/view?usp=sharing) |

> **¿Por qué no está el proyecto en este repositorio?** No fue posible subirlo aquí por temas de almacenamiento: el proyecto incluye el núcleo del emulador compilado para dos arquitecturas (`libfbneo_libretro_android.so`, de unos 63 MB y 45 MB) y el ZIP completo supera el límite de tamaño de archivos de GitHub. Por eso el código fuente y el APK se comparten mediante los enlaces de Google Drive de arriba. Aquí se publica la documentación del proyecto.

Para instalar el APK, descárgalo en el teléfono y permite *«Instalar apps de origen desconocido»* cuando Android lo pida.

---

## Índice

0. [Descargas](#descargas)
1. [Características](#características)
2. [Capturas de la interfaz](#capturas-de-la-interfaz)
3. [Arquitectura](#arquitectura)
4. [Diagrama de flujo del programa completo](#diagrama-de-flujo-del-programa-completo)
5. [Cómo funciona el modo 1 vs 1](#cómo-funciona-el-modo-1-vs-1)
6. [Código clave](#código-clave)
7. [Compilar el proyecto](#compilar-el-proyecto)
8. [Cómo jugar](#cómo-jugar)
9. [Controles](#controles)
10. [Estructura del proyecto](#estructura-del-proyecto)
11. [Solución de problemas](#solución-de-problemas)
12. [Licencias](#licencias)

---

## Características

- Biblioteca de juegos: importa uno o varios `.zip` de Neo Geo sin descomprimir ni renombrar; arma sola la BIOS `neogeo.zip` si el romset la trae.
- Controles táctiles: palanca de 8 direcciones, botones **A B C D**, atajos **A+B** y **C+D**, **COIN** y **START**. También funciona con mando Bluetooth/USB y teclado.
- Render con **OpenGL ES 2.0**, audio con `AudioTrack`, *modo ahorro* (540 px de alto), filtro suave, recorte de bordes negros y pantalla completa inmersiva.
- Estados guardados, memory card y NVRAM del Neo Geo (solo en modo un jugador).
- **Multijugador 1 vs 1** por Wi-Fi (red local u hotspot) o Bluetooth, con sincronización *lockstep* determinista y retardo de botones calculado según la latencia del enlace.

---

## Capturas de la interfaz

> **Nota:** las pantallas de esta sección son **ilustraciones fieles a la distribución y a los textos del código** (colores, botones y mensajes salen de `MainActivity.java` y `TouchControls.java`). No son capturas tomadas de un teléfono. Para reemplazarlas por capturas reales, guarda las tuyas en `docs/img/` con **los mismos nombres de archivo**.

| Biblioteca de juegos | Menú multijugador |
|:---:|:---:|
| <img src="docs/img/ui-biblioteca.png" width="420"> | <img src="docs/img/ui-multijugador.png" width="420"> |
| Lista de ROMs, **+ AGREGAR ROM** y **MULTIJUGADOR 1 VS 1**. | Crear partida (jugador 1), unirme (jugador 2) o ver la ayuda. |

| Crear partida (jugador 1) | Unirme a una partida (jugador 2) |
|:---:|:---:|
| <img src="docs/img/ui-crear-partida.png" width="420"> | <img src="docs/img/ui-unirme.png" width="420"> |
| Muestra la IP del teléfono y espera al otro jugador. | Lista las partidas halladas por Wi-Fi, los Bluetooth emparejados o permite escribir la IP. |

| Pantalla de juego con controles táctiles | Menú durante una partida en línea |
|:---:|:---:|
| <img src="docs/img/ui-juego.png" width="420"> | <img src="docs/img/ui-menu-en-linea.png" width="420"> |
| Palanca a la izquierda; A B C D, A+B y C+D a la derecha; COIN y START abajo; botón de menú ≡ arriba. | En línea no se puede reiniciar ni usar estados: el menú ofrece **Terminar partida en línea**. |

---

## Arquitectura

El programa se organiza en cuatro capas. La interfaz y la red viven en Java; el emulador corre en su propio hilo y habla con el código nativo por JNI.

<p align="center"><img src="docs/img/arquitectura.png" width="640" alt="Arquitectura por capas"></p>

| Capa | Archivos | Responsabilidad |
|---|---|---|
| **Interfaz** (hilo principal) | `MainActivity`, `TouchControls`, `GameRenderer`, `RomManager` | Biblioteca, menús, permisos, controles táctiles, dibujo OpenGL e importación de ROMs. |
| **Red** | `NetLobby`, `NetSession` | Crear/buscar partidas, saludo, medición de latencia y sincronización de botones por cuadro. |
| **Emulación** (hilo `emu`) | `EmuThread`, `Emu` | Bucle de cuadros, audio, intercambio de botones en línea y puente JNI. |
| **Nativa** | `frontend.c`, `libfbneo_libretro_android.so` | Frontend libretro (video, audio, **dos puertos de entrada**, estados) y el núcleo FBNeo. |

---

## Diagrama de flujo del programa completo

<p align="center"><a href="docs/img/diagrama-flujo.svg"><img src="docs/img/diagrama-flujo.png" width="100%" alt="Diagrama de flujo completo"></a></p>

*(Haz clic en la imagen para abrir la versión vectorial `.svg` y ampliarla sin perder calidad.)*

### Explicación paso a paso

**Inicio.** `MainActivity.onCreate()` arma la interfaz y comprueba que el teléfono sea **ARM** cargando `libneoframe.so`. Si no lo es (por ejemplo, un emulador x86), muestra un aviso y no continúa.

**1 · Biblioteca de juegos.** `showLibrary()` lista los `.zip` guardados. Desde aquí el usuario puede:
- **Agregar ROM:** `RomManager.importUris()` valida el zip, lo copia a la carpeta interna de la app y, si trae BIOS, arma `neogeo.zip`. Luego vuelve a la biblioteca.
- **Tocar un juego:** inicia una partida de un jugador (salta directo al paso 3).
- **Multijugador 1 vs 1:** pasa al paso 2.

**2 · Conexión 1 vs 1.** Cada teléfono elige su rol:
- **Crear partida (jugador 1):** se elige el juego, se abre el puerto **TCP 7777**, se anuncia la partida por **UDP 7778** y se escucha por **Bluetooth RFCOMM**.
- **Unirme (jugador 2):** busca partidas por Wi-Fi (UDP), muestra los dispositivos Bluetooth emparejados o permite escribir la IP.
- **Saludo `NetSession`:** se verifica la app (`MAGIC` y versión), que el invitado **tenga el mismo juego**, y se mide la latencia con 9 pings para fijar el **retardo de botones**. Si algo falla se muestra el motivo y se regresa a la biblioteca.

**3 · Arranque del emulador.** `startGame()` crea el hilo `EmuThread` (con 16 MB de pila, porque FBNeo la necesita al cargar), carga el núcleo y la ROM con `nativeLoadCore()` y `nativeLoadGame()`, lee los datos de video/audio y prepara `AudioTrack`. Si la carga falla, avisa que el núcleo, la ROM o la BIOS no son válidos. En línea, además ejecuta `syncNet()`: un cuadro de calentamiento, el anfitrión envía su estado guardado y el invitado lo carga, de modo que **ambos teléfonos empiezan idénticos**.

**4 · Bucle de juego (≈ 60 veces por segundo).** En cada cuadro:
1. Ejecuta las tareas pendientes (por ejemplo, guardar un estado).
2. **En línea:** `net.exchange()` envía los botones locales, espera los del otro jugador y los reparte (J1 → puerto 0, J2 → puerto 1). **Un jugador:** los botones locales van al puerto 0.
3. `nativeRunFrame()` ejecuta un cuadro del núcleo; este lee la entrada mediante `input_state_cb()`.
4. El video se dibuja con `GameRenderer` y el audio se escribe en `AudioTrack` en modo bloqueante, lo que **marca el ritmo** de 60 FPS.
5. Si la partida sigue y la conexión está viva, repite; si no, sale.

**Entrada.** En paralelo, el hilo de interfaz recoge la pantalla táctil, el mando y el teclado, y `pushPad()` combina todo en una sola máscara de botones (`localMask`) que el bucle de juego lee en cada cuadro.

**Menú ≡.** Permite continuar, guardar/cargar estado, ajustar pantalla y sonido, o salir. En línea solo ofrece **Terminar partida en línea**, porque pausar o reiniciar dejaría al otro jugador esperando.

**Cierre.** `nativeUnload()` guarda NVRAM y memory card, se cierra la red y se regresa a la biblioteca.

---

## Cómo funciona el modo 1 vs 1

Cada teléfono ejecuta **el juego completo**; entre ellos solo viajan los **botones de cada cuadro** (unos pocos bytes). Como FBNeo es determinista, si los dos reciben las mismas entradas en el mismo cuadro, ven exactamente la misma partida. Esta técnica se llama *lockstep*.

<p align="center"><img src="docs/img/diagrama-red-lockstep.png" width="760" alt="Protocolo lockstep"></p>

1. **Descubrimiento.** El invitado emite un broadcast UDP (puerto 7778); el anfitrión responde con su nombre y juego. La conexión es TCP (7777) o Bluetooth RFCOMM.
2. **Saludo.** Se valida la versión y que el invitado tenga el juego. Se miden 9 pings y se toma la mediana del tiempo de ida y vuelta (RTT). El **retardo de botones** se calcula como `d = ceil((RTT/2 + 8 ms) / 16.67 ms)`, limitado entre 2 y 12 cuadros.
3. **Estado inicial.** El anfitrión comprime su estado guardado y lo envía; el invitado lo carga.
4. **Bucle.** En cada cuadro `f` cada teléfono envía sus botones marcados para el cuadro `f + d` y espera los del otro (hasta 10 s). Así, cuando llega el cuadro `f + d`, ya tiene los dos juegos de botones.
5. **Salida.** Al terminar se envía `Q` y el otro jugador ve «El otro jugador salió de la partida».

**Quién es quién:** el anfitrión es el **jugador 1 (puerto 0)** y el invitado el **jugador 2 (puerto 1)**.

---

## Código clave

### 1. Entrada local → máscara de botones
Los botones táctiles, físicos y de la palanca se combinan en una máscara. En línea solo se guarda en `NetSession.localMask`; el bucle de emulación decide qué puerto recibe cada máscara.

<p align="center"><img src="docs/img/codigo-pushpad.png" width="760"></p>

### 2. Botones Neo Geo → bits de libretro
`maskFor()` traduce cada botón de pantalla al bit que espera el núcleo. **COIN** equivale a `SELECT` en libretro.

<p align="center"><img src="docs/img/codigo-botones.png" width="460"></p>

### 3. Saludo y medición de latencia (anfitrión)
Anuncia el juego, comprueba que el invitado lo tenga, mide 9 pings y calcula el retardo de botones.

<p align="center"><img src="docs/img/codigo-saludo-host.png" width="760"></p>

### 4. Intercambio de botones por cuadro
Es el corazón del modo en línea: envía los botones propios, **bloquea hasta recibir los del otro jugador** y los reparte (`pads[0]` = jugador 1, `pads[1]` = jugador 2).

<p align="center"><img src="docs/img/codigo-exchange.png" width="460"></p>

### 5. Bucle de emulación
Cada vuelta intercambia botones (si es en línea), los asigna a los puertos 0 y 1 con `nativeSetPad`, ejecuta un cuadro con `nativeRunFrame` y envía el video al renderer.

<p align="center"><img src="docs/img/codigo-bucle-emulacion.png" width="760"></p>

### 6. Lectura de los dos puertos en el frontend nativo
Cuando FBNeo pregunta por un botón, `input_state_cb()` responde con la máscara del puerto 0 o del puerto 1.

<p align="center"><img src="docs/img/codigo-frontend-entrada.png" width="760"></p>

---

## Compilar el proyecto

Descarga el [proyecto completo](https://drive.google.com/file/d/1N1yjY1xWLi-Z9l51HX5ZGPsY3sZ5zODE/view?usp=sharing) y descomprímelo antes de empezar.

**Requisitos:** Android Studio Flamingo (o superior), JDK 17, **Android SDK**, **NDK `25.1.8937393`** y **CMake `3.22.1`**.

1. Abre la carpeta del proyecto con *File > Open*.
2. Verifica que exista `local.properties` junto a `settings.gradle` con la ruta de tu SDK. Android Studio suele crearlo solo; si no, créalo a mano. Ejemplo en Windows:
   ```properties
   sdk.dir=C\:\\Users\\TU_USUARIO\\AppData\\Local\\Android\\Sdk
   ```
3. En *Tools > SDK Manager > SDK Tools* instala **NDK (Side by side) 25.1.8937393** y **CMake 3.22.1**.
4. *File > Sync Project with Gradle Files*.
5. Conecta un teléfono con depuración USB y pulsa **Run ▶**, o genera el APK con *Build > Build Bundle(s)/APK(s) > Build APK(s)*.

> El proyecto necesita una CPU **ARM** (teléfono real, no emulador x86).

---

## Cómo jugar

### Un jugador
1. **+ AGREGAR ROM** y elige uno o varios `.zip` de Neo Geo (sin descomprimir).
2. Si un juego no abre, agrega también `neogeo.zip` (BIOS). Algunos sets «clon» necesitan además el zip del juego padre.
3. Toca el juego. Pulsa **COIN** y luego **START**. Mantén presionado un juego para borrarlo.

### 1 contra 1 (dos teléfonos)
**Requisitos:** los dos con esta app y **el mismo `.zip`** del juego agregado.

- **Wi-Fi (recomendado):** los dos en la misma red, o uno comparte su *punto de acceso* y el otro se conecta.
- **Bluetooth:** empareja los dos teléfonos una vez en *Ajustes de Android > Bluetooth*.

1. Pantalla principal → **MULTIJUGADOR 1 VS 1**.
2. **Teléfono A:** *Crear partida* y elegir el juego. Es el **jugador 1**.
3. **Teléfono B:** *Unirme a una partida* y elegir la partida de la lista (o *Escribir la IP*). Es el **jugador 2**.
4. Al conectar, los dos arrancan sincronizados.
5. **Importante:** el **jugador 2 debe meter su propia moneda.** En su teléfono pulsa **COIN**, espera un segundo y pulsa **START**. Aparece *Here Comes a New Challenger* y ambos eligen equipo.

En línea no se puede pausar, reiniciar ni usar estados guardados. Si la app pasa a segundo plano, la partida termina.

---

## Controles

| Acción | Pantalla táctil | Mando físico | Teclado |
|---|---|---|---|
| Mover | Palanca (8 direcciones) | Cruceta o stick | Flechas |
| Botones A B C D | A B C D | A / B / X / Y | Z X A S |
| A+B / C+D | Botones **A+B** y **C+D** | L1 / R1 | — |
| Moneda | **COIN** | Select | Espacio |
| Iniciar | **START** | Start | Enter |
| Menú | Botón ≡ | Mode / Menú | Atrás |

---

## Estructura del proyecto

```
NeoGeoKOF/
├── README.md
├── docs/img/                         ← diagramas, capturas de código e ilustraciones
├── docs/fuentes/                     ← fuentes de los diagramas (Graphviz / Python)
├── local.properties                  ← ruta del SDK (propia de cada PC)
└── app/src/main/
    ├── AndroidManifest.xml           ← permisos: Internet, Wi-Fi, Bluetooth
    ├── cpp/
    │   ├── CMakeLists.txt
    │   └── frontend.c                ← frontend libretro (video, audio, 2 puertos de entrada)
    ├── jniLibs/<abi>/libfbneo_libretro_android.so   ← núcleo FBNeo (arm64-v8a, armeabi-v7a)
    └── java/com/neoplayer/kof/
        ├── MainActivity.java         ← interfaz, biblioteca, menús, lobby
        ├── EmuThread.java            ← hilo y bucle de emulación
        ├── Emu.java                  ← puente JNI
        ├── GameRenderer.java         ← OpenGL ES 2.0
        ├── TouchControls.java        ← palanca y botones táctiles
        ├── RomManager.java           ← importación de ROMs y BIOS
        ├── NetLobby.java             ← crear/buscar partidas (Wi-Fi y Bluetooth)
        └── NetSession.java           ← saludo y sincronización lockstep
```

**Puertos y permisos:** TCP `7777` (juego), UDP `7778` (búsqueda automática). Permisos: Internet y estado de red/Wi-Fi (solo red local) y Bluetooth (`BLUETOOTH_CONNECT` en Android 12+).

---

## Solución de problemas

| Mensaje o síntoma | Causa y solución |
|---|---|
| `SDK location not found` | Falta `local.properties`. Créalo con `sdk.dir=...` (ver [Compilar el proyecto](#compilar-el-proyecto)). |
| `NDK not configured … 25.1.8937393` | Instala el NDK y CMake desde el SDK Manager y sincroniza de nuevo. Suele aparecer junto al error anterior. |
| `cannot find symbol … BluetoothDevice` | Falta `import android.bluetooth.BluetoothDevice;` en `MainActivity.java` (ya incluido en esta versión). |
| «Reiniciar no disponible en línea» | Es normal: en línea no se reinicia ni se pausa. Toca **▶ Continuar**. |
| El jugador 2 solo ve jugar al jugador 1 | El jugador 2 debe pulsar **COIN** y luego **START** en **su** teléfono. |
| «Te falta el juego …zip» | Los dos teléfonos deben tener el mismo `.zip` con el mismo nombre. |
| «Los dos teléfonos deben tener la misma versión de la app» | Instala el mismo APK en ambos. |
| No aparece la partida en la lista | Confirma que están en la misma red Wi-Fi, o escribe la IP que muestra el jugador 1. |
| La partida se siente con retraso | Prefiere Wi-Fi sobre Bluetooth; la app ajusta el retardo de botones sola. |
| El juego no abre | Agrega `neogeo.zip` (BIOS) y, si es un clon, el zip del juego padre. |

---

## Licencias

FBNeo (núcleo libretro) tiene su propia licencia no comercial (ver [github.com/finalburnneo/FBNeo](https://github.com/finalburnneo/FBNeo)). El núcleo precompilado procede del repositorio Swordfish90/LemuroidCores. Usa únicamente ROMs que poseas legalmente.
