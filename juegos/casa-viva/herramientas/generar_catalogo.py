#!/usr/bin/env python3
"""Genera el catálogo de objetos de Casa Viva.

Cada habitación tiene 7 categorías y cada categoría 10 variantes (una por
estilo). El resultado se escribe en datos/catalogo.json (lo consume el juego y
el pipeline de arte) y datos/catalogo.csv (para revisarlo en Google Sheets).

Uso:  python3 herramientas/generar_catalogo.py
"""

import csv
import json
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA_JSON = RAIZ / "datos" / "catalogo.json"
SALIDA_CSV = RAIZ / "datos" / "catalogo.csv"

# Los 10 estilos son las 10 variantes de cada objeto. La rareza es fija por
# estilo para que el jugador aprenda rápido qué vale más.
ESTILOS = [
    ("moderno", "Moderno", "comun", "clean modern, neutral tones, smooth surfaces"),
    ("nordico", "Nórdico", "comun", "scandinavian, light oak, white and soft grey, cozy textiles"),
    ("rustico", "Rústico", "comun", "rustic farmhouse, reclaimed wood, warm earthy tones"),
    ("minimalista", "Minimalista", "comun", "minimalist, very few elements, monochrome"),
    ("industrial", "Industrial", "rara", "industrial loft, black metal, exposed brick, concrete"),
    ("boho", "Boho", "rara", "bohemian, rattan, macrame, terracotta and mustard"),
    ("retro", "Retro", "rara", "1970s retro, orange and teal, rounded shapes"),
    ("clasico", "Clásico", "epica", "classic elegant, carved wood, damask, gold details"),
    ("tropical", "Tropical", "epica", "tropical, palm leaves, bamboo, vivid greens"),
    ("art_deco", "Art Déco", "legendaria", "art deco luxury, geometric gold, velvet, marble"),
]

RAREZAS = {
    # precio base en monedas, puntos de afinidad al colocarlo, requisito de afinidad
    "comun": {"precio": 200, "afinidad_colocar": 0, "afinidad_min": 0},
    "rara": {"precio": 500, "afinidad_colocar": 0, "afinidad_min": 0},
    "epica": {"precio": 1100, "afinidad_colocar": 0, "afinidad_min": 3},
    "legendaria": {"precio": 2600, "afinidad_colocar": 40, "afinidad_min": 7},
}

AFINIDAD_ESTILO_GUSTADO = 25

HABITANTES = {
    "lucia": {"nombre": "Lucía", "gustos": ["boho", "tropical", "nordico"]},
    "andres": {"nombre": "Andrés", "gustos": ["industrial", "minimalista", "moderno"]},
    "rosa": {"nombre": "Rosa", "gustos": ["clasico", "rustico", "retro"]},
    "sofi": {"nombre": "Sofi", "gustos": ["retro", "moderno", "boho"]},
    "tomas": {"nombre": "Tomás", "gustos": ["tropical", "moderno", "rustico"]},
}

# (id, nombre, habitante dueño, fase de lanzamiento, categorías)
# Cada categoría: (nombre visible, nombre en inglés para el prompt de arte, peso de precio)
HABITACIONES = [
    ("sala", "Sala", "lucia", "lanzamiento", [
        ("Tapete", "area rug", 0.8),
        ("Papel tapiz", "wallpaper", 0.9),
        ("Lámpara", "floor lamp", 0.8),
        ("Sofá", "sofa", 1.3),
        ("Mesa de centro", "coffee table", 1.0),
        ("Cortinas", "curtains", 0.9),
        ("Decoración de pared", "wall art", 0.8),
    ]),
    ("cocina", "Cocina", "rosa", "lanzamiento", [
        ("Piso", "kitchen floor tiles", 0.9),
        ("Revestimiento", "kitchen backsplash", 0.9),
        ("Lámpara colgante", "pendant lamp", 0.8),
        ("Gabinetes", "kitchen cabinets", 1.3),
        ("Mesa y sillas", "dining table with chairs", 1.2),
        ("Electrodomésticos", "stove and fridge", 1.2),
        ("Decoración", "kitchen decor and plants", 0.8),
    ]),
    ("dormitorio", "Dormitorio principal", "andres", "lanzamiento", [
        ("Tapete", "bedroom rug", 0.8),
        ("Papel tapiz", "wallpaper", 0.9),
        ("Lámpara de noche", "bedside lamp", 0.8),
        ("Cama", "double bed", 1.4),
        ("Armario", "wardrobe", 1.2),
        ("Cortinas", "curtains", 0.9),
        ("Cuadros", "framed pictures", 0.8),
    ]),
    ("cuarto_sofi", "Cuarto de Sofi", "sofi", "lanzamiento", [
        ("Tapete", "teen room rug", 0.8),
        ("Papel tapiz", "wallpaper", 0.9),
        ("Lámpara", "desk lamp", 0.8),
        ("Cama", "single bed", 1.3),
        ("Escritorio", "desk", 1.1),
        ("Estantería", "bookshelf", 1.0),
        ("Decoración", "posters and fairy lights", 0.8),
    ]),
    ("cuarto_tomas", "Cuarto de Tomás", "tomas", "actualizacion_1", [
        ("Tapete de juego", "kids play rug", 0.8),
        ("Papel tapiz", "wallpaper", 0.9),
        ("Lámpara", "kids lamp", 0.8),
        ("Cama", "kids bed", 1.3),
        ("Baúl de juguetes", "toy chest", 1.0),
        ("Estantería", "shelf with collections", 1.0),
        ("Decoración", "kids room decor", 0.8),
    ]),
    ("bano", "Baño", "lucia", "actualizacion_1", [
        ("Piso", "bathroom floor tiles", 0.9),
        ("Revestimiento", "bathroom wall tiles", 0.9),
        ("Espejo con luz", "lighted mirror", 0.9),
        ("Lavamanos", "sink vanity", 1.1),
        ("Bañera", "bathtub", 1.3),
        ("Textiles", "towels and bath mat", 0.8),
        ("Decoración", "bathroom plants and decor", 0.8),
    ]),
    ("estudio", "Estudio", "andres", "actualizacion_2", [
        ("Tapete", "study rug", 0.8),
        ("Papel tapiz", "wallpaper", 0.9),
        ("Lámpara de escritorio", "architect desk lamp", 0.8),
        ("Escritorio", "large desk", 1.3),
        ("Silla", "office chair", 1.0),
        ("Biblioteca", "library bookcase", 1.2),
        ("Decoración", "study decor, globe and plants", 0.8),
    ]),
    ("jardin", "Jardín", "rosa", "actualizacion_2", [
        ("Suelo", "garden ground and path", 0.9),
        ("Cerca", "garden fence", 0.9),
        ("Iluminación exterior", "garden lights", 0.8),
        ("Muebles de exterior", "outdoor furniture set", 1.3),
        ("Plantas", "garden plants and flower beds", 1.0),
        ("Elemento central", "fountain or gazebo", 1.4),
        ("Casa de Coco", "dog house", 0.9),
    ]),
]

# Las habitaciones más avanzadas cuestan más: acompaña el aumento de monedas por nivel.
MULTIPLICADOR_POR_HABITACION = 0.12


def slug(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "_".join(sin_tildes.lower().replace("/", " ").split())


def redondear(valor, paso=10):
    return int(round(valor / paso) * paso)


def generar():
    objetos = []
    for indice, (hab_id, hab_nombre, dueno, fase, categorias) in enumerate(HABITACIONES):
        mult_hab = 1 + MULTIPLICADOR_POR_HABITACION * indice
        gustos = HABITANTES[dueno]["gustos"]
        for orden_cat, (cat_nombre, cat_ingles, peso) in enumerate(categorias):
            cat_id = slug(cat_nombre)
            for orden_var, (est_id, est_nombre, rareza, est_prompt) in enumerate(ESTILOS):
                datos_rareza = RAREZAS[rareza]
                afinidad = datos_rareza["afinidad_colocar"]
                if est_id in gustos:
                    afinidad += AFINIDAD_ESTILO_GUSTADO
                objetos.append({
                    "id": f"{hab_id}.{cat_id}.{est_id}",
                    "habitacion": hab_id,
                    "categoria": cat_id,
                    "variante": orden_var + 1,
                    "nombre": f"{cat_nombre} {est_nombre}",
                    "estilo": est_id,
                    "rareza": rareza,
                    "precio": redondear(datos_rareza["precio"] * peso * mult_hab),
                    "habitante": dueno,
                    "le_gusta_al_habitante": est_id in gustos,
                    "afinidad_al_colocar": afinidad,
                    "afinidad_minima": datos_rareza["afinidad_min"],
                    "fase": fase,
                    "orden_categoria": orden_cat + 1,
                    "asset": f"casa/{hab_id}/{cat_id}/{est_id}.png",
                    "prompt_arte": (
                        f"Isometric 2D game asset, single {cat_ingles}, {est_prompt}, "
                        "cozy casual mobile game style, soft lighting, clean outline, "
                        "transparent background, no text"
                    ),
                })
    return objetos


def resumen(objetos):
    lineas = [f"Objetos: {len(objetos)}"]
    for hab_id, hab_nombre, _, fase, _ in HABITACIONES:
        de_hab = [o for o in objetos if o["habitacion"] == hab_id]
        total = sum(o["precio"] for o in de_hab)
        minimo = sum(
            min(o["precio"] for o in de_hab if o["categoria"] == cat)
            for cat in {o["categoria"] for o in de_hab}
        )
        lineas.append(
            f"  {hab_nombre:<22} {fase:<16} {len(de_hab)} objetos | "
            f"completar barato: {minimo:>6} | colección completa: {total:>7}"
        )
    lineas.append(f"Colección total: {sum(o['precio'] for o in objetos)} monedas")
    return "\n".join(lineas)


def main():
    objetos = generar()
    catalogo = {
        "version": 1,
        "estilos": [
            {"id": e, "nombre": n, "rareza": r} for e, n, r, _ in ESTILOS
        ],
        "rarezas": RAREZAS,
        "habitantes": HABITANTES,
        "habitaciones": [
            {"id": h, "nombre": n, "habitante": d, "fase": f, "orden": i + 1}
            for i, (h, n, d, f, _) in enumerate(HABITACIONES)
        ],
        "objetos": objetos,
    }
    SALIDA_JSON.write_text(json.dumps(catalogo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with SALIDA_CSV.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(objetos[0].keys()))
        escritor.writeheader()
        escritor.writerows(objetos)
    print(resumen(objetos))


if __name__ == "__main__":
    main()
