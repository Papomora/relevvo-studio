# 7. Roadmap, KPIs y riesgos

Sprints de 2 semanas. ≈ 30 semanas hasta el lanzamiento global, con los
agentes trabajando en paralelo y una persona directora aprobando y probando.
Las fechas son relativas a la semana 1 del proyecto.

## Fase 0 — Preproducción (semanas 1–2, sprint 1)

| Agente | Entrega |
|---|---|
| `productor` | Repo, tablero de tareas, sprints 1–4 detallados |
| `disenador-juego` | GDD cerrado (docs 01–03 revisados), economía v1 en hoja de cálculo |
| `arte-pipeline` | Guía de estilo + 1 ranura completa (sofá × 10 variantes) como prueba del pipeline de IA |
| `guionista-localizacion` | Biblia de personajes + guion del capítulo Sala |
| `dev-firebase` | Proyecto Firebase, interfaces `IAuth/ICloudSave/IRemoteConfig/IAnalytics` con simulados |
| `qa-automatizacion` | Proyecto Unity 6 vacío con CI verde (pruebas + build AAB) |
| `release-android` | Cuenta de Play Console, paquete reservado, prueba interna recibiendo builds |

**Criterio de salida:** un AAB vacío llega solo a prueba interna; el sofá en 10
estilos está aprobado; economía v1 firmada por la persona directora.

## Fase 1 — Prototipo jugable / vertical slice (semanas 3–8, sprints 2–4)

| Agente | Entrega |
|---|---|
| `dev-match3` | Lógica completa (especiales, combos, 3 obstáculos, 3 objetivos) + vista con animaciones |
| `qa-automatizacion` | Bot simulador funcionando; validador en modo estricto |
| `disenador-niveles` | 30 niveles de la Sala validados por el bot |
| `dev-casa-meta` | Sala jugable: 7 ranuras, selector de 10 variantes, compra, colocación, monedas y estrellas |
| `arte-pipeline` | Sala completa: 70 objetos + fondo + fichas del match-3 |
| `guionista-localizacion` | Lucía y Coco con reacciones; tutorial |

**Criterio de salida:** prueba con 10 personas reales: ¿terminan la Sala?, ¿quieren seguir? (meta: ≥ 7 de 10 juegan > 20 min sin que se les pida).

## Fase 2 — Alfa (semanas 9–16, sprints 5–8)

| Agente | Entrega |
|---|---|
| `dev-casa-meta` | 4 habitaciones de lanzamiento, 5 habitantes, afinidad 1–10, pedidos, sets, álbum |
| `dev-firebase` | Auth anónimo + vincular Google/Play Games, guardado en la nube, Remote Config, Analytics, Crashlytics |
| `monetizacion-anuncios` | AdMob + UMP; x2 monedas, +5 movimientos, vidas, cofre |
| `retencion-liveops` | Racha diaria + salvar racha, racha de victorias, notificaciones locales, diccionario de eventos |
| `disenador-niveles` | 150 niveles |
| `arte-pipeline` | 280 objetos (4 habitaciones), 5 personajes con expresiones |
| `guionista-localizacion` | 4 capítulos en es; en y pt-BR del capítulo 1 |

**Criterio de salida:** todo el bucle completo funciona offline y sincroniza; cero fallos bloqueantes conocidos.

## Fase 3 — Beta cerrada (semanas 17–22, sprints 9–11)

- Prueba cerrada en Google Play con ≥ 12 testers durante ≥ 14 días (requisito para cuentas personales nuevas) — idealmente 30–50 personas.
- 300 niveles, localización completa, ficha de tienda, Data safety, borrado de cuenta, App Check, FCM.
- Primer evento en vivo (fin de semana de monedas x1,5) para probar el flujo de LiveOps.
- Ajuste de economía con datos reales.

**Criterio de salida:** D1 ≥ 35 % y sesión media ≥ 8 min en la beta; ≥ 99,5 % de usuarios sin fallos.

## Fase 4 — Soft launch (semanas 23–26, sprints 12–13)

- Producción solo en 1–3 países (ej. Colombia, Perú, Filipinas) con lanzamiento escalonado.
- Experimentos A/B en Remote Config: monedas por nivel, límite de x2, ciclo de racha.
- Activar compras pequeñas (paquete inicial, sin anuncios) si los KPIs lo justifican.

**Criterio de salida (KPIs abajo)** → lanzamiento global. Si no se cumplen, 2 sprints más de iteración antes de escalar.

## Fase 5 — Lanzamiento global y LiveOps (semana 27 en adelante)

Calendario repetible cada 2 semanas:
- +50 niveles (pipeline de niveles + bot).
- 1 evento en vivo principal + 1 menor.
- Cada 6–8 semanas: habitación nueva (Actualización 1: Cuarto de Tomás + Baño; Actualización 2: Estudio + Jardín; luego expansiones).
- Mensual: informe de KPIs con decisiones; revisión de requisitos de Play.

## KPIs objetivo

| Métrica | Soft launch | Global (meta) |
|---|---|---|
| Retención D1 | ≥ 38 % | ≥ 42 % |
| Retención D7 | ≥ 14 % | ≥ 18 % |
| Retención D30 | ≥ 5 % | ≥ 7 % |
| Sesiones por usuario activo al día | ≥ 3 | ≥ 4 |
| % usuarios con racha ≥ 7 días (de los activos al D7) | ≥ 40 % | ≥ 50 % |
| Anuncios con recompensa por usuario activo al día | 3–5 | 4–6 |
| Usuarios sin fallos | ≥ 99,5 % | ≥ 99,7 % |
| Tasa de victoria niveles normales | 70–85 % | 70–85 % |

## Riesgos y mitigación

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Producir 560 objetos de arte coherentes | Alto | Lotes de 10 por ranura con referencia fija, guía de estilo estricta, curación humana, lanzar con 280 |
| Niveles insuficientes o mal calibrados | Alto | Bot simulador desde la Fase 1, calibración semanal con datos reales |
| Mercado saturado (Royal Match, Homescapes) | Alto | Diferenciarse en libertad de estilo (10 variantes) y afinidad; prueba de concepto con creatividades de anuncios antes de escalar |
| Economía rota (demasiado fácil o lenta) | Medio | Todo en Remote Config + A/B; métricas de ganado vs. gastado |
| Fraude de recompensas de anuncios | Bajo-Medio | Callback de recompensa + SSV con Cloud Function en escalado |
| Cambios de políticas de Google Play | Medio | Revisión mensual automatizada por `release-android` |
| Costos de Firebase al crecer | Bajo | Un documento de guardado y escrituras con debounce; pasar a Blaze solo con Functions |

## Costos fijos de arranque (aprox.)

- Google Play Console: USD 25 (pago único).
- Unity Personal: gratis bajo el umbral de ingresos de Unity (verificar los términos vigentes).
- Firebase plan Spark: gratis en beta; Blaze (pago por uso) cuando se usen Cloud Functions.
- AdMob: gratis (genera ingresos).
- Generación de arte con IA: según el plan de la herramienta (Magnific/Higgsfield ya disponibles para el estudio).
