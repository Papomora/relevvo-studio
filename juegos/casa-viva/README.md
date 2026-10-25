# Casa Viva — plan maestro (título de trabajo)

Juego para **Android** en el que el jugador **remodela una casa habitación por
habitación** y se gana el cariño de **sus habitantes**. Los objetos de la casa
(tapetes, lámparas, papel tapiz, camas, decoración…) se compran con **monedas**
que se ganan jugando **niveles tipo match-3** (estilo Candy Crush). Cada objeto
tiene **10 variaciones**.

Esta carpeta es el punto de partida del proyecto: diseño, arquitectura,
organización por agentes, automatización y roadmap. Está pensada para
convertirse en su propio repositorio cuando arranque el desarrollo.

## Resumen en una página

| Tema | Decisión |
|---|---|
| Plataforma | Solo Android (teléfonos), orientación vertical |
| Motor | Unity 6 LTS (C#), 2D/URP, Addressables + Play Asset Delivery |
| Bucle principal | Jugar nivel match-3 → ganar monedas, estrellas y afinidad → comprar y colocar objetos → la casa y la historia avanzan |
| Casa (lanzamiento) | 8 habitaciones × 7 categorías × 10 variantes = **560 objetos** |
| Las 10 variantes | 10 estilos fijos (Moderno, Nórdico, Rústico, Minimalista, Industrial, Boho, Retro, Clásico, Tropical, Art Déco) con 4 rarezas |
| Habitantes | 5 personajes con afinidad (niveles 1–10), gustos de estilo y pedidos |
| Monedas | Soft currency de los niveles; un anuncio con recompensa las duplica |
| Rachas | Racha diaria + racha de victorias; se puede salvar con un anuncio |
| Anuncios | AdMob, solo **con recompensa** al inicio (opt-in), con límites diarios |
| Firebase | Registro (Auth), guardado en la nube (Firestore), Remote Config, Analytics, Crashlytics, FCM |
| Duración | 300 niveles al lanzar + 50 cada 2 semanas; colección opcional de 560 objetos; eventos en vivo |
| Equipo | 12 agentes especializados de Claude Code + una persona que produce y aprueba |

## Índice

1. [Concepto y diseño del juego](docs/01-concepto-y-diseno.md) — bucle, match-3, casa, habitantes y afinidad.
2. [Catálogo y contenido](docs/02-catalogo-y-contenido.md) — habitaciones, categorías, las 10 variantes, rarezas, sets, pipeline de arte.
3. [Economía, retención y anuncios](docs/03-economia-retencion-anuncios.md) — monedas, precios, rachas, x2 con anuncios, eventos, rejugabilidad.
4. [Arquitectura técnica y Firebase](docs/04-arquitectura-y-firebase.md) — módulos de Unity, modelo de datos, reglas, offline-first.
5. [Organización por agentes](docs/05-agentes.md) — quién hace qué, entradas/salidas, flujo de trabajo.
6. [Automatización](docs/06-automatizacion.md) — CI/CD, bot simulador de niveles, pipeline de contenido, Remote Config, Play Console.
7. [Roadmap, KPIs y riesgos](docs/07-roadmap.md) — fases, sprints, criterios de salida.

## Qué hay ya listo en esta carpeta

| Ruta | Qué es |
|---|---|
| `.claude/agents/*.md` | Los 12 agentes como subagentes de Claude Code, listos para usar en el repo del juego |
| `herramientas/generar_catalogo.py` | Genera el catálogo completo (560 objetos) con ID, precio, rareza, gustos y prompt de arte |
| `herramientas/validar_datos.py` | Valida catálogo, niveles y Remote Config (lo corre el CI en cada PR) |
| `datos/catalogo.json` / `datos/catalogo.csv` | Catálogo generado (el CSV se puede abrir en Google Sheets para ajustarlo) |
| `datos/remote_config_defaults.json` | Parámetros de economía, rachas y anuncios ajustables sin publicar versión |
| `datos/niveles/nivel_0001.json` | Ejemplo del formato de nivel match-3 |
| `firebase/firestore.rules` | Reglas de seguridad: cada jugador solo lee/escribe sus datos |
| `automatizacion/ci/android-ci.yml` | Workflow de GitHub Actions: pruebas, build AAB y subida a prueba interna |

Regenerar el catálogo después de cambiar estilos, precios o habitaciones:

```bash
python3 herramientas/generar_catalogo.py
python3 herramientas/validar_datos.py   # --estricto exige métricas del bot en cada nivel
```

## Cómo arrancar (semana 1)

1. Crear el repositorio del juego (`casa-viva`) y copiar esta carpeta a su raíz.
2. Crear el proyecto Unity 6 LTS dentro de `unity/` y el proyecto Firebase (Android, `com.relevvo.casaviva` o el paquete definitivo).
3. Mover `automatizacion/ci/android-ci.yml` a `.github/workflows/` y cargar los secretos que lista.
4. Abrir Claude Code en el repo: los agentes de `.claude/agents/` quedan disponibles. Empezar con el **productor** para convertir la Fase 0 del roadmap en tareas.
