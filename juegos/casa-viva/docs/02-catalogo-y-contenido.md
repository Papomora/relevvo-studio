# 2. Catálogo y contenido

## Estructura: habitación → categoría → 10 variantes

Cada objeto de la casa es una **ranura** (ej.: "Sofá de la sala") con **10
variantes**, una por estilo. Así el jugador siempre entiende qué está eligiendo,
el arte se produce por lotes coherentes y cada estilo forma un **set**.

### Las 10 variantes (estilos) y su rareza

| # | Estilo | Rareza | Precio base* | Requisito |
|---|---|---|---|---|
| 1 | Moderno | Común | 200 | — |
| 2 | Nórdico | Común | 200 | — |
| 3 | Rústico | Común | 200 | — |
| 4 | Minimalista | Común | 200 | — |
| 5 | Industrial | Rara | 500 | — |
| 6 | Boho | Rara | 500 | — |
| 7 | Retro | Rara | 500 | — |
| 8 | Clásico | Épica | 1.100 | Afinidad 3 con el dueño |
| 9 | Tropical | Épica | 1.100 | Afinidad 3 con el dueño |
| 10 | Art Déco | Legendaria | 2.600 | Afinidad 7 con el dueño |

\* El precio final = precio base × peso de la categoría (0,8 decoración … 1,4
cama) × multiplicador de habitación (+12 % por cada habitación más avanzada).
Todo vive en `herramientas/generar_catalogo.py` y se puede sobrescribir con
Remote Config sin publicar versión.

### Habitaciones (8) y categorías (7 por habitación)

| # | Habitación | Dueño | Fase | Categorías |
|---|---|---|---|---|
| 1 | Sala | Lucía | Lanzamiento | Tapete, Papel tapiz, Lámpara, Sofá, Mesa de centro, Cortinas, Decoración de pared |
| 2 | Cocina | Rosa | Lanzamiento | Piso, Revestimiento, Lámpara colgante, Gabinetes, Mesa y sillas, Electrodomésticos, Decoración |
| 3 | Dormitorio principal | Andrés | Lanzamiento | Tapete, Papel tapiz, Lámpara de noche, Cama, Armario, Cortinas, Cuadros |
| 4 | Cuarto de Sofi | Sofi | Lanzamiento | Tapete, Papel tapiz, Lámpara, Cama, Escritorio, Estantería, Decoración |
| 5 | Cuarto de Tomás | Tomás | Actualización 1 | Tapete de juego, Papel tapiz, Lámpara, Cama, Baúl de juguetes, Estantería, Decoración |
| 6 | Baño | Lucía | Actualización 1 | Piso, Revestimiento, Espejo con luz, Lavamanos, Bañera, Textiles, Decoración |
| 7 | Estudio | Andrés | Actualización 2 | Tapete, Papel tapiz, Lámpara de escritorio, Escritorio, Silla, Biblioteca, Decoración |
| 8 | Jardín | Rosa | Actualización 2 | Suelo, Cerca, Iluminación exterior, Muebles de exterior, Plantas, Elemento central, Casa de Coco |

**Total: 8 × 7 × 10 = 560 objetos** (280 en el lanzamiento, 140 por
actualización). Expansiones posteriores (ático, sótano, piscina, casa de playa
de un evento) siguen el mismo molde: +70 objetos por habitación.

### Cifras de la colección (salida del generador)

| Habitación | Completarla con lo más barato | Colección completa (70 objetos) |
|---|---|---|
| Sala | 1.300 | 46.150 |
| Cocina | 1.590 | 56.460 |
| Dormitorio principal | 1.690 | 59.930 |
| Cuarto de Sofi | 1.820 | 64.680 |
| Cuarto de Tomás | 1.970 | 69.420 |
| Baño | 2.160 | 76.170 |
| Estudio | 2.350 | 83.060 |
| Jardín | 2.650 | 94.100 |
| **Total** | **15.530** | **549.970** |

Lectura de diseño: **avanzar en la historia es barato** (≈ 20–30 niveles por
habitación) y **coleccionarlo todo es una meta de largo plazo** (meses de
juego). Esa diferencia es la que hace el juego largo sin frustrar: siempre
hay algo que comprar, pero nunca te bloquea.

## Sets de estilo

Colocar las 7 categorías de **un mismo estilo** en una habitación completa un
**set**:
- Bono único: 300–1.000 monedas según rareza + 150 de afinidad.
- Insignia en el álbum y marco especial en el modo foto.
- 8 habitaciones × 10 estilos = **80 sets** para coleccionar.

## Álbum de colección

Pantalla que muestra los 560 objetos (siluetas los que faltan). Hitos por
cantidad (50, 100, 200…) dan cofres. Se apoya en la psicología de colección y
es la principal fuente de rejugabilidad fuera de los niveles.

## Fuentes de objetos además de la tienda

Para que la colección no dependa solo de monedas:
- **Racha diaria**: el día 7 de cada ciclo regala un objeto raro aleatorio no poseído.
- **Regalos de afinidad**: niveles 2, 5 y 8 regalan un objeto de un estilo que le gusta al habitante.
- **Eventos**: variantes exclusivas de temporada (navidad, halloween…) fuera de las 10 base → contenido extra sin romper el molde.
- **Pase de temporada (post-lanzamiento)**: camino gratuito + camino premium.

## Pipeline de arte (automatizable)

Cada objeto del catálogo trae su `prompt_arte` y su ruta `asset`. Flujo:

1. **Guía de estilo** (agente de arte + persona): paleta, ángulo isométrico
   fijo (30°), grosor de contorno, iluminación desde arriba-izquierda, tamaño
   del lienzo por categoría.
2. **Generación**: lote de 10 variantes por ranura con IA de imagen
   (Magnific/Higgsfield ya conectados al estudio, o Midjourney/SDXL), usando
   el `prompt_arte` + una imagen de referencia de la ranura para mantener
   tamaño y posición.
3. **Curación humana**: se aprueban/rechazan en una hoja (columna `estado`).
   Siempre revisión humana: la IA no debe ser la última palabra en el arte que
   llega al jugador.
4. **Post-proceso automático** (script): quitar fondo, recortar, escalar a la
   resolución objetivo, comprobar que el ancla/pivote coincide con la ranura,
   generar miniatura del selector, comprimir (ASTC en Android).
5. **Empaquetado**: Addressables agrupados por habitación → se descargan como
   *asset packs* de Play Asset Delivery (la sala viene instalada; el resto
   *fast-follow* / bajo demanda).
6. **Verificación**: test automático que recorre `catalogo.json` y falla si
   falta un asset, una miniatura o un texto localizado.

Volumen estimado: 280 objetos al lanzar + fondos de 4 habitaciones + 5
personajes con ~8 expresiones + fichas y efectos del match-3.

## Localización

Textos en tablas de Unity Localization (`es`, `en`, `pt-BR`). Los nombres de
objeto se componen como "{categoría} {estilo}" para que 560 nombres salgan de
56 + 10 cadenas por idioma.
