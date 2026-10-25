# 1. Concepto y diseño del juego

## Pitch

> Una familia hereda una casa vieja. Tú la remodelas habitación por habitación,
> eligiendo el estilo de cada objeto, mientras resuelves niveles de combinar
> fichas. Cada habitante tiene sus gustos: si los consientes, te cuentan su
> historia y te regalan objetos únicos.

Referentes de mercado: *Homescapes*, *Gardenscapes*, *Royal Match*, *Project
Makeover*. La diferencia de Casa Viva: **libertad real de estilo** (10 variantes
por objeto, no 3) y **afinidad con los habitantes** como segundo eje de progreso.

## Bucle principal

```
 ┌────────────────────────────────────────────────────────────────┐
 │  1. Jugar nivel match-3 (2–3 min)                              │
 │       ↓ victoria                                                │
 │  2. Recompensa: monedas + 1 estrella + afinidad del habitante  │
 │       ↓ (opcional) ver anuncio → monedas x2                    │
 │  3. Casa: gastar estrella en una tarea ("arreglar la sala")    │
 │       y monedas en elegir el objeto (10 variantes)             │
 │       ↓                                                         │
 │  4. Reacción del habitante (le gusta / le encanta)             │
 │       → sube afinidad → diálogo, regalo, objeto exclusivo      │
 │       ↓                                                         │
 │  5. Habitación completa → se abre la siguiente → volver a 1    │
 └────────────────────────────────────────────────────────────────┘
```

Tres monedas de progreso, cada una con un papel distinto:

| Recurso | Se gana | Sirve para | Por qué existe |
|---|---|---|---|
| **Monedas** | Ganar niveles, rachas, cofres, anuncios x2 | Comprar objetos (las 10 variantes) | Es la moneda que el jugador "persigue" |
| **Estrellas** | 1 por nivel ganado | Ejecutar tareas de la historia (reparar, abrir habitación) | Ata la historia al ritmo de los niveles; impide que se "compre" el avance |
| **Afinidad** | Niveles del capítulo del habitante, colocar estilos que le gustan, cumplir pedidos | Niveles 1–10 por habitante: diálogos, regalos, objetos legendarios | Segundo eje de progreso, emocional y de colección |

Las **gemas** (moneda premium) quedan fuera del lanzamiento; se agregan solo si
se activan compras dentro de la app (ver roadmap).

## Sesión típica (5–10 min)

1. Abrir → recompensa de la racha diaria (con animación de "día N").
2. 2–4 niveles. Tras cada victoria: botón **"x2 con anuncio"**.
3. Gastar estrellas en 1–2 tareas, elegir variantes, ver la reacción del habitante.
4. Revisar pedido del día del habitante (ej.: "Rosa quiere algo rústico en la cocina").
5. Salir con algo pendiente: un cofre que abre en 4 h, la racha de mañana, un pedido a medias.

## Motor match-3

### Tablero
- Cuadrícula hasta 9×9 con formas irregulares (celdas vacías).
- 6 colores base de fichas temáticas (botón, carrete, taza, cojín, llave, hoja). Niveles fáciles usan 4–5 colores.
- Gravedad hacia abajo, relleno desde generadores definidos por nivel.
- Detección de "sin movimientos" → barajar automático.
- Pista visual tras 5 s sin jugar.

### Fichas especiales (por combinación)
| Combinación | Especial | Efecto |
|---|---|---|
| 4 en línea | **Cinta métrica** (horizontal/vertical) | Limpia fila o columna |
| L o T | **Pintura en bomba** | Explosión 3×3 |
| Cuadro 2×2 | **Mariposa** | Vuela a un objetivo pendiente |
| 5 en línea | **Brocha arcoíris** | Elimina todas las fichas de un color |
| Especial + especial | Combos (cruz, mega bomba, tablero limpio…) | 10 combinaciones definidas |

### Obstáculos (se introducen de a uno, cada ~15 niveles)
Polvo (capa bajo la ficha, 1–2 golpes), cajas (1–3 golpes), cinta adhesiva
(encadena ficha), pintura que se expande, baldosas rotas, objetos que hay que
"bajar" hasta el fondo, burbujas, candados con llave.

### Objetivos de nivel
Recolectar N fichas de color · limpiar todo el polvo · bajar objetos · romper
cajas · mezcla de 2–3 objetivos. Límite por **movimientos** (no por tiempo).

### Potenciadores
- **Antes del nivel:** martillo, cohete inicial, bomba inicial.
- **Durante:** martillo (1 celda), escoba (1 fila), tijera (1 columna), barajar.
- Se ganan en cofres, rachas, regalos de afinidad y eventos.

### Dificultad
Curva en dientes de sierra: cada 10 niveles hay 1 "difícil" y cada 20 uno
"súper difícil" (más monedas, marcados en el mapa). Los niveles se validan con
un bot simulador antes de publicarlos (ver [automatización](06-automatizacion.md)).

## La casa

- Vista 2D isométrica por habitación, cámara con paneo y zoom suave.
- Cada habitación tiene **7 ranuras** (categorías). Una ranura empieza en estado
  "viejo/roto". La tarea de la historia la arregla con una estrella y abre el
  selector de **10 variantes**.
- La primera variante de cada ranura se elige gratis entre 3 comunes (para
  enseñar el selector); el resto se compra con monedas.
- **Cambiar de variante es libre** una vez comprada: el inventario guarda todo.
- Habitación completa (7 ranuras arregladas) → escena de celebración + se abre
  la siguiente habitación.
- **Modo foto**: capturar la habitación y compartirla (crecimiento orgánico).

## Habitantes y afinidad

| Habitante | Habitaciones | Le gusta | Personalidad |
|---|---|---|---|
| **Lucía** (mamá) | Sala, Baño | Boho, Tropical, Nórdico | Creativa, organiza la familia |
| **Andrés** (papá) | Dormitorio principal, Estudio | Industrial, Minimalista, Moderno | Arquitecto frustrado, ordenado |
| **Rosa** (abuela) | Cocina, Jardín | Clásico, Rústico, Retro | Dueña original de la casa, guarda secretos |
| **Sofi** (16) | Cuarto de Sofi | Retro, Moderno, Boho | Música, quiere su propio espacio |
| **Tomás** (8) | Cuarto de Tomás | Tropical, Moderno, Rústico | Aventurero, colecciona cosas |
| **Coco** (perro) | Guía en toda la casa | — | Mascota que acompaña el tutorial y da pistas |

**Cómo sube la afinidad** (valores iniciales, ajustables por Remote Config):

| Acción | Puntos |
|---|---|
| Ganar un nivel del capítulo del habitante | +10 |
| Colocar un objeto de un estilo que le gusta en su habitación | +25 |
| Colocar el estilo Art Déco (legendario) | +40 |
| Cumplir su pedido diario | +60 |
| Completar un set de estilo en su habitación | +150 |

**Niveles de afinidad 1–10** (curva creciente: 100, 250, 450, 700…). Cada nivel
da algo: diálogo/escena nueva, potenciador, bono permanente de +2 % de monedas
en sus niveles, y en el **nivel 7** se habilita comprar sus objetos
**legendarios (Art Déco)**. En el nivel 10 se desbloquea su "historia secreta"
(capítulo especial con niveles propios).

La afinidad nunca baja: el juego premia, no castiga, los gustos del jugador.

## Narrativa

Historia por capítulos (1 capítulo = 1 habitación ≈ 25–40 niveles), con
diálogos cortos (máx. 3 burbujas por escena). Arco general: la familia llega a
la casa de Rosa, la remodela y descubre por qué Rosa no quería venderla. Cada
habitante tiene un mini-arco que se abre con la afinidad.

## Público y tono

- Adultos y jóvenes casuales (18–45, principalmente LatAm al inicio, español
  neutro + inglés + portugués).
- Clasificación de edad general (IARC "Todos/3+"), **sin dirigirlo a niños**:
  evita las restricciones de la política de Familias de Google Play sobre anuncios.
- Tono cálido, colorido, humor amable; nada de castigos agresivos ni temporizadores de vidas abusivos.
