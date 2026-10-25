# 5. Organización por agentes

El desarrollo se reparte entre **12 agentes especializados** (subagentes de
Claude Code definidos en [`.claude/agents/`](../.claude/agents/)) y **una persona**
que hace de directora del proyecto: aprueba diseño y arte, prueba en el
teléfono y publica. Los agentes producen; la persona decide.

## Mapa de agentes

| # | Agente | Responde por | Produce | Lo consume |
|---|---|---|---|---|
| 1 | `productor` | Plan, backlog, sprints, coordinación, criterios de "terminado" | `planificacion/sprint-NN.md`, issues | Todos |
| 2 | `disenador-juego` | Reglas, economía, balance, Remote Config | `docs/`, `datos/remote_config_defaults.json`, `datos/catalogo.json` (vía generador) | Devs, niveles, liveops |
| 3 | `dev-match3` | Motor de puzzle (lógica pura + vista) | `unity/Assets/_CasaViva/Match3/` + pruebas | Niveles, QA |
| 4 | `disenador-niveles` | Niveles y curva de dificultad | `datos/niveles/*.json` con métricas del bot | Match-3, QA |
| 5 | `dev-casa-meta` | Casa, catálogo, selector de 10 variantes, habitantes, afinidad, economía en cliente | `Casa/`, `Catalogo/`, `Habitantes/`, `Economia/` | UI, QA |
| 6 | `guionista-localizacion` | Historia, diálogos, pedidos, textos en es/en/pt | Tablas de localización, guiones por capítulo | Casa, liveops |
| 7 | `arte-pipeline` | Guía de estilo, prompts, curación, post-proceso, Addressables | `arte/`, `herramientas/arte/`, grupos de Addressables | Casa, release |
| 8 | `dev-firebase` | Auth, guardado en la nube, reglas, Remote Config, Functions, App Check | `Backend/`, `firebase/` | Todos los sistemas con datos |
| 9 | `monetizacion-anuncios` | AdMob, UMP, ubicaciones, límites, SSV | `Anuncios/` | Economía, retención |
| 10 | `retencion-liveops` | Rachas, cofres, notificaciones, eventos, analítica y KPIs | `Retencion/`, `LiveOps/`, plan de eventos, informes | Productor, diseño |
| 11 | `qa-automatizacion` | Pruebas, CI/CD, bot simulador, revisiones de arquitectura | `unity/Assets/Tests/`, `.github/workflows/`, `herramientas/bot/` | Todos (puerta de calidad) |
| 12 | `release-android` | Builds AAB, firma, Play Console, políticas, ficha de tienda | `release/`, notas de versión, checklist | Persona directora |

## Cómo trabajan juntos

```
                    ┌──────────────┐
  Persona ────────► │  productor   │ ◄──── informes de KPIs (retencion-liveops)
  (aprueba)         └──────┬───────┘
                           │ tareas con criterios de aceptación
      ┌────────────┬───────┼──────────────┬───────────────┐
      ▼            ▼       ▼              ▼               ▼
 disenador-   dev-match3  dev-casa-meta  dev-firebase   arte-pipeline
 juego ──datos──►  │  ◄── disenador-      │  ▲            │  ▲
   │               │      niveles         │  │            │  │
   ▼               ▼                      ▼  │            ▼  │
 guionista-   monetizacion-anuncios   retencion-liveops   (curación
 localizacion                                              humana)
      └────────────┴──────────┬──────────┴───────────────┘
                              ▼
                     qa-automatizacion  (CI verde = puerta)
                              ▼
                       release-android ──► Play Console (persona publica)
```

Reglas de colaboración:
1. **Contrato por datos.** Diseño entrega archivos de datos (catálogo, niveles,
   Remote Config); los devs nunca escriben números de balance en el código.
2. **Interfaces primero.** `dev-firebase` y `monetizacion-anuncios` publican
   primero las interfaces (`IAuth`, `ICloudSave`, `IAds`…) con implementación
   simulada, para que los demás no se bloqueen.
3. **Una rama por tarea**, PR pequeño, `qa-automatizacion` revisa y el CI debe
   estar verde. Nadie fusiona con pruebas rojas.
4. **La persona aprueba** tres cosas que nunca se delegan: arte final, cambios
   de economía en producción y publicación en Play Console.
5. **Paralelismo por fase.** En cada sprint corren en paralelo los agentes cuyas
   tareas no dependen entre sí (ver roadmap). Se lanzan juntos desde Claude Code
   pidiendo al productor que reparta el sprint.

## Definición de "terminado" (para cualquier agente)

- Código con pruebas (EditMode para lógica, PlayMode para flujos críticos).
- CI verde: pruebas + build Android + validación de datos.
- Eventos de analítica del sistema instrumentados.
- Textos en tablas de localización (nada de texto fijo en el código).
- Si toca economía o anuncios: parámetro en Remote Config con valor por defecto.
- Nota breve en el PR: qué cambió, cómo probarlo en el teléfono.

## Cómo invocarlos en Claude Code

Desde la raíz del repo del juego:

- "Productor: arma el sprint 3 a partir de la Fase 1 del roadmap."
- "Usa `disenador-niveles` para crear los niveles 21–40 de la cocina y validarlos con el bot."
- "Lanza en paralelo `dev-casa-meta` (selector de variantes) y `dev-firebase` (guardado en la nube) según el sprint 5."
- "`retencion-liveops`: informe semanal de rachas y anuncios con los datos exportados de Analytics."

Tareas recurrentes que conviene programar (tareas programadas de Claude o
cron del CI): informe semanal de KPIs, generación quincenal del lote de 50
niveles, revisión mensual de requisitos de Google Play.
