# 6. Automatización

Objetivo: que lo repetitivo (probar, compilar, validar contenido, balancear
niveles, publicar en prueba interna, informar KPIs) ocurra solo, y que las
personas y agentes dediquen su tiempo a diseño y calidad.

## Mapa de pipelines

| Pipeline | Disparador | Qué hace | Dueño |
|---|---|---|---|
| **CI de PR** | Cada pull request | Valida datos, pruebas EditMode/PlayMode, pruebas de reglas de Firestore, build AAB | `qa-automatizacion` |
| **Entrega continua** | Fusión a `main` | Build firmado + subida a **prueba interna** de Google Play | `release-android` |
| **Catálogo** | Cambio en el generador | Regenera `catalogo.json/csv`; el CI falla si el generado no está al día | `disenador-juego` |
| **Niveles** | Lote nuevo / cada noche | Bot juega 2.000 partidas por nivel, escribe métricas, reporta niveles fuera de rango | `disenador-niveles` |
| **Arte** | Lote aprobado en la hoja de curación | Post-proceso, miniaturas, compresión, verificación contra el catálogo | `arte-pipeline` |
| **Remote Config** | Cambio aprobado en `remote_config_defaults.json` | `firebase deploy --only remoteconfig` (plantilla versionada; rollback desde la consola) | `dev-firebase` |
| **Reglas de Firestore** | Cambio en `firebase/` | Pruebas en emulador + `firebase deploy --only firestore:rules` | `dev-firebase` |
| **Informe de KPIs** | Semanal | Lee exportación de Analytics (BigQuery en escalado) y escribe el informe con acciones | `retencion-liveops` |
| **Requisitos de Play** | Mensual / antes de cada fase | Revisa target API, políticas y Data safety; actualiza el checklist | `release-android` |

El workflow listo para copiar está en
[`automatizacion/ci/android-ci.yml`](../automatizacion/ci/android-ci.yml).
Usa **GameCI** (`unity-test-runner`, `unity-builder`) para correr Unity en
GitHub Actions y `upload-google-play` para la prueba interna.

## El bot simulador de niveles (pieza clave)

Hacer el juego largo exige cientos de niveles bien calibrados. A mano no escala.

1. `Match3/Logica` es C# puro y determinista → se compila también como
   biblioteca .NET en `herramientas/bot/`.
2. El bot juega cada nivel N veces con semillas distintas usando una
   estrategia codiciosa: prioriza movimientos que avanzan objetivos, luego los
   que crean especiales, luego los más bajos del tablero (generan cascadas).
3. Escribe `metricas_bot` en el JSON: tasa de victoria, movimientos sobrantes
   promedio, percentiles.
4. `validar_datos.py --estricto` rechaza niveles fuera del rango de su dificultad.
5. Calibración con datos reales: cada semana se compara la tasa de victoria
   real (Analytics) con la del bot; el factor de corrección por tipo de
   obstáculo se guarda y se aplica a los lotes nuevos.

Con esto, `disenador-niveles` produce un lote de 50 niveles en un sprint y el
juego puede sostener **+50 niveles cada 2 semanas** después del lanzamiento.

Más adelante: generador procedural asistido (propone tableros a partir de
plantillas y el bot los filtra) y el **desafío diario** generado
automáticamente cada noche.

## Validación de datos

`herramientas/validar_datos.py` corre en cada PR y revisa:
- Catálogo: ids únicos, las 10 variantes en cada ranura, estilos/habitantes/habitaciones conocidos, precios positivos.
- Niveles: campos obligatorios, tablero rectangular ≤ 9×9, objetivos conocidos y coherentes con el tablero, métricas del bot en rango (modo estricto).
- Remote Config: JSON válido, claves en snake_case.

Cuando exista el proyecto Unity, se agrega la verificación de que cada objeto
del catálogo tenga su asset, su miniatura y sus textos localizados.

## Automatización con los agentes

- **Sprint**: el `productor` lee el roadmap, escribe el sprint y lanza en paralelo a los agentes sin dependencias.
- **Tareas programadas** (Claude o cron del CI):
  - Lunes: `retencion-liveops` → informe semanal de KPIs.
  - Cada 2 semanas: `disenador-niveles` → lote de 50 niveles validados por el bot, en un PR.
  - Mensual: `release-android` → revisión de requisitos de Google Play.
- **Revisión automática**: cada PR pasa por `qa-automatizacion` además del CI.

## Observabilidad en producción

- Crashlytics: alerta si la tasa de usuarios sin fallos baja de 99,5 % o aparece un ANR nuevo frecuente.
- Remote Config como interruptor: todas las funciones nuevas nacen detrás de una bandera para poder apagarlas sin publicar.
- Lanzamientos escalonados en producción (10 % → 50 % → 100 %) vigilando Crashlytics y retención D1.
