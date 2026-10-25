# 3. Economía, retención y anuncios

Todos los números de este documento son **hipótesis iniciales**. Viven en
`datos/remote_config_defaults.json` y se ajustan con Firebase Remote Config
(y A/B testing) sin publicar una versión nueva.

## Monedas por nivel

| Concepto | Monedas |
|---|---|
| Victoria nivel normal | 50 |
| Victoria nivel difícil (1 de cada 10) | 75 |
| Victoria nivel súper difícil (1 de cada 20) | 100 |
| Bono por movimiento sobrante ("fiesta final") | +2 por movimiento, máx. +20 |
| Bono de afinidad (nivel ≥ 2 con el dueño del capítulo) | +2 % por nivel de afinidad |
| **Anuncio "x2 monedas"** tras la victoria | duplica el total de ese nivel |

Promedio esperado ≈ 65 monedas por nivel sin anuncios, ≈ 90 con el uso típico
de x2. Un capítulo (≈ 30 niveles) da ≈ 2.000–2.700 monedas, frente a
1.300–2.650 para completar la habitación con lo más barato: **siempre sobra
para 2–6 variantes extra por habitación**, que es lo que engancha a coleccionar.

## Vidas

5 vidas, 1 cada 30 min. Perder un nivel cuesta 1 vida; ganar no. Sin vidas: esperar,
pedir a un amigo (post-lanzamiento) o **ver un anuncio = 1 vida** (máx. 3 al día).
Vidas infinitas temporales como premio de rachas y eventos.

## Rachas (para que no pierdan la racha)

### 1. Racha diaria (inicio de sesión)
- Ciclo de 7 días con premios crecientes: 50 → 75 → 100 → potenciador → 150 → 200 → **cofre con objeto raro**.
- Se reinicia el ciclo, pero el **contador total** sigue (hitos de 30, 60, 100, 365 días con marcos y objetos exclusivos).
- Cuenta con jugar **1 nivel** en el día (no solo abrir la app).
- **Salvar la racha**: si faltaste ayer, durante 48 h aparece "¿Salvar tu racha de N días?":
  - Ver **1 anuncio** (máx. 1 vez por semana), o
  - Usar un **Protector de racha** (se gana en el día 7 y en eventos; se guarda máx. 2).
- **Notificación local** a la hora habitual del jugador: "Tu racha de 12 días te espera 🔥" (solo si dio permiso; máx. 1 al día).

### 2. Racha de victorias
- Ganar niveles seguidos da potenciadores gratis al empezar el siguiente: 1 → cohete, 2 → + bomba, 3 → + brocha arcoíris.
- Perder la reinicia. Al perder, el anuncio de "+5 movimientos" también la protege (incentivo fuerte y opcional).

### 3. Pedidos diarios de habitantes
Cada día 3 pedidos ("Rosa quiere 2 objetos rústicos", "gana 3 niveles en la sala").
Cumplirlos da afinidad + monedas. Dan una razón distinta para volver cada día.

## Anuncios

Principio: **el anuncio es un regalo que el jugador elige**, nunca un castigo.

| Ubicación | Tipo | Recompensa | Límite (inicial) |
|---|---|---|---|
| Tras victoria | Con recompensa | Monedas x2 | 10 al día |
| Al perder | Con recompensa | +5 movimientos (1 por intento) | 5 al día |
| Racha perdida | Con recompensa | Salvar racha | 1 por semana |
| Sin vidas | Con recompensa | +1 vida | 3 al día |
| Cofre diario | Con recompensa | Abrir sin esperar 4 h | 2 al día |
| Ruleta diaria | Con recompensa | 1 giro extra | 1 al día |
| Intersticial | Pantalla completa | — | **Apagado al lanzar**. Si se activa: desde el nivel 30, máx. 1 cada 4 niveles y cada 4 min, nunca tras una derrota |

Reglas técnicas:
- **Google AdMob** con **mediación** (agregar AppLovin/Meta/Unity Ads cuando el volumen lo justifique).
- Consentimiento con **Google UMP** (GDPR/leyes de privacidad) antes de pedir anuncios.
- Recompensa entregada **solo** en el callback de "recompensa ganada"; validación del lado del servidor (SSV de AdMob → Cloud Function) en la fase de escalado si aparece fraude.
- Precarga del anuncio con recompensa para que el botón nunca falle; si no hay anuncio, el botón se oculta (no se muestra un botón muerto).
- Compra opcional **"Sin anuncios + x2 permanente"** cuando se activen compras dentro de la app.

## Rejugabilidad y duración

Capas para que el juego dure meses:

1. **Niveles**: 300 al lanzar, +50 cada 2 semanas (pipeline automatizado de niveles + bot).
2. **Colección**: 560 objetos, 80 sets, álbum con hitos.
3. **Afinidad**: 5 habitantes × 10 niveles con historias secretas.
4. **Rediseño libre**: cambiar variantes compradas en cualquier momento + modo foto.
5. **Eventos en vivo** (calendario de LiveOps, cada uno 3–7 días):
   - Carrera de niveles (gana N niveles antes que otros 4 jugadores simulados/reales).
   - Habitación temporal (casa de playa, cabaña de navidad) con objetos exclusivos.
   - Recolección de fichas especiales en todos los niveles por una recompensa.
   - Fin de semana de monedas x1,5.
6. **Desafío diario**: un nivel generado cada día, igual para todos, con premio.
7. **Niveles maestros** (post-lanzamiento): versiones duras de niveles viejos para jugadores al día.

## Ingresos (orden de activación)

1. Lanzamiento: solo anuncios con recompensa.
2. Soft launch +4 semanas: compras pequeñas (paquete inicial, monedas, sin anuncios) con Google Play Billing.
3. Escalado: pase de temporada mensual.

## Métricas que gobiernan la economía

- Monedas ganadas vs. gastadas por día y por cohorte (meta: el jugador gasta 70–90 % de lo que gana).
- % de jugadores que compran variantes no necesarias (meta > 50 % al día 7).
- Anuncios con recompensa vistos por usuario activo al día (meta 3–6).
- Tasa de victoria por nivel (meta por tipo: normal 70–85 %, difícil 35–50 %, súper difícil 20–35 %).
- Rachas: % de usuarios con racha ≥ 7 días; uso de "salvar racha".
