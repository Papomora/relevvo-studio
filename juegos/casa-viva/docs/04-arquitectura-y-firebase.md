# 4. Arquitectura técnica y Firebase

## Stack

| Capa | Elección | Motivo |
|---|---|---|
| Motor | **Unity 6 LTS** (C#), URP 2D | Estándar del género match-3/decoración; SDKs oficiales de Firebase y AdMob para Unity; gran ecosistema |
| Contenido | Addressables + **Play Asset Delivery** | El AAB base debe quedar < 200 MB; habitaciones se descargan aparte |
| Animación | DOTween + Spine o animación 2D de Unity para personajes | Animaciones de fichas y "juice" baratas en CPU |
| Asincronía | UniTask | Async/await sin asignaciones; ideal para llamadas a Firebase |
| UI | uGUI (o UI Toolkit para pantallas de menú) | Madurez en móviles |
| Localización | Unity Localization | es / en / pt-BR |
| Backend | **Firebase** (ver abajo) | Pedido del cliente; registro y guardado sin servidor propio |
| Anuncios | Google Mobile Ads (AdMob) + UMP | Mediación disponible, consentimiento integrado |
| Inicio de sesión | Firebase Auth anónimo → vincular con **Google** / Play Games Services v2 | Cero fricción al empezar, no se pierde el progreso al cambiar de teléfono |

Requisitos de Google Play a vigilar (cambian cada año; el agente de release los verifica antes de cada fase):
- *Target API level* exigido por Play en el momento de publicar (en 2026: Android 15 / API 35 o superior).
- Formato **AAB** obligatorio, firma con Play App Signing.
- Cuentas personales de desarrollador nuevas: **prueba cerrada con al menos 12 testers durante 14 días** antes de poder pasar a producción. Planificarlo en la beta.
- Formulario de **Seguridad de los datos** (Data safety) coherente con Firebase + AdMob.

## Módulos del cliente (Unity)

```
unity/Assets/_CasaViva/
├── Core/          Arranque, inyección de servicios, eventos, guardado local, reloj confiable
├── Match3/
│   ├── Logica/    C# puro, sin MonoBehaviour: tablero, reglas, especiales, objetivos, RNG con semilla
│   ├── Vista/     Fichas, animaciones, entrada táctil (solo lee eventos de Logica)
│   └── Niveles/   Carga de JSON de niveles, validador de esquema
├── Casa/          Habitaciones, ranuras, colocación, selector de 10 variantes, modo foto
├── Catalogo/      Lectura de catalogo.json, precios efectivos (catálogo + Remote Config)
├── Habitantes/    Afinidad, gustos, pedidos diarios, diálogos
├── Economia/      Monedas, estrellas, vidas, potenciadores, transacciones con registro
├── Retencion/     Rachas, cofres, ruleta, notificaciones locales
├── Anuncios/      Fachada IAds (AdMob real / simulado en editor y pruebas)
├── Backend/       Fachadas IAuth, ICloudSave, IRemoteConfig, IAnalytics (Firebase / simulado)
├── LiveOps/       Eventos con calendario desde Remote Config
└── UI/            Pantallas, navegación, tutoriales
```

Reglas de arquitectura (las hace cumplir el agente de QA en revisión):
1. **`Match3/Logica` no depende de Unity** → se prueba en milisegundos y el **bot simulador** juega miles de partidas sin abrir el editor.
2. Todo servicio externo (Firebase, AdMob) va detrás de una **interfaz** con implementación simulada → pruebas sin red y el juego funciona offline.
3. La economía solo cambia a través de `Economia.Transaccion(motivo, delta)` → cada cambio queda registrado (analítica y antitrampa).
4. Datos de contenido (catálogo, niveles, textos) son **archivos de datos**, nunca valores en el código.

## Offline-first y guardado

- El juego guarda **localmente** siempre (archivo cifrado ligero + copia de respaldo).
- Sincroniza con Firestore en momentos clave (fin de nivel, compra, cada 60 s como máximo, al pasar a segundo plano), con *debounce*.
- Conflictos: gana el guardado con mayor `progreso.nivelMax`; en empate, el `actualizadoEn` más reciente. Si difieren mucho, se pregunta al jugador cuál conservar.
- Esto mantiene el uso de Firestore dentro del plan gratuito (Spark: 50 000 lecturas y 20 000 escrituras por día) durante beta y soft launch: ≈ 10 escrituras por sesión.

## Firebase: qué se usa y para qué

| Servicio | Uso | Fase |
|---|---|---|
| **Authentication** | Registro: anónimo al instalar; vincular con Google/Play Games para respaldo | Alfa |
| **Cloud Firestore** | Perfil + guardado en la nube | Alfa |
| **Remote Config** | Economía, límites de anuncios, calendario de eventos, banderas de funciones, A/B | Alfa |
| **Analytics** | Eventos de juego, embudos, cohortes; exportar a BigQuery en escalado | Alfa |
| **Crashlytics** | Errores y ANR | Prototipo |
| **Cloud Messaging** | Push de eventos y recordatorios no locales | Beta |
| **App Check** (Play Integrity) | Que solo la app oficial acceda a Firestore | Beta |
| **Cloud Functions** | Validar recompensas de anuncios (SSV), eventos competitivos, borrado de cuenta | Escalado (requiere plan Blaze) |

### Modelo de datos (Firestore)

```
usuarios/{uid}
  nombre: string                 # opcional, para eventos
  creadoEn: timestamp
  proveedor: "anonimo" | "google" | "play_games"
  pais: string                   # del dispositivo, para analítica
  versionApp: string

usuarios/{uid}/guardado/principal
  version: 1
  actualizadoEn: timestamp
  progreso:   { nivelMax: 57, capitulo: "cocina", tareasHechas: ["sala.t01", ...] }
  economia:   { monedas: 1830, estrellas: 2, vidas: 5, vidasRecargaEn: timestamp, potenciadores: { martillo: 2, ... } }
  casa:       { "sala.sofa": "boho", "sala.tapete": "nordico", ... }      # ranura → estilo colocado
  inventario: ["sala.sofa.boho", "sala.sofa.moderno", ...]              # ids del catálogo comprados
  habitantes: { lucia: { puntos: 640, nivel: 3, pedidos: [...] }, ... }
  rachas:     { diaria: 12, ultimoDia: "2026-10-25", protectores: 1, salvadaEnSemana: "2026-W43", victorias: 2 }
  anuncios:   { dia: "2026-10-25", x2: 4, movimientos: 1, vidas: 0 }
  sets:       ["sala.nordico"]
```

Un solo documento de guardado (< 100 KB aun con todo el catálogo) = 1 lectura al
abrir y 1 escritura por sincronización. Las reglas están en
[`firebase/firestore.rules`](../firebase/firestore.rules): cada usuario solo lee
y escribe sus propios documentos.

### Antitrampa (proporcional a un juego de un jugador)
- Al lanzar: lógica en el cliente + validaciones de rango en las reglas (monedas no negativas, tamaños razonables).
- Escalado: SSV de AdMob a Cloud Function que acredita la recompensa; detección de saltos anómalos de monedas en BigQuery. Solo si hay eventos competitivos con premios reales se mueve más lógica al servidor.

### Privacidad
- Política de privacidad publicada (puede vivir en el sitio de Relevvo).
- Botón **"Borrar mi cuenta y datos"** dentro del juego (requisito de Google Play cuando hay creación de cuentas).

## Formato de nivel (JSON)

Ejemplo completo en [`datos/niveles/nivel_0001.json`](../datos/niveles/nivel_0001.json).

```json
{
  "id": 1, "capitulo": "sala", "dificultad": "normal",
  "movimientos": 25, "colores": 4, "semilla": 1001,
  "tablero": ["#########", "..."],          // filas: '.' celda, '#' vacío, 'P' polvo, 'C' caja
  "objetivos": [{ "tipo": "recolectar", "color": "rojo", "cantidad": 20 }],
  "metricas_bot": { "tasa_victoria": 0.82, "partidas": 2000, "movs_sobrantes_prom": 6.1 }
}
```

`metricas_bot` lo escribe el simulador; el CI rechaza niveles sin métricas o
fuera del rango de su dificultad.

## Telemetría mínima (Analytics)

`nivel_inicio`, `nivel_fin` (resultado, movimientos usados, potenciadores),
`objeto_comprado` (id, precio, rareza), `objeto_colocado`, `afinidad_sube`,
`racha_actualizada`, `racha_salvada` (método), `anuncio_ofrecido` /
`anuncio_visto` / `recompensa_entregada` (ubicación), `tutorial_paso`,
`sesion_fin`. Con ellos se calculan todos los KPIs del roadmap.
