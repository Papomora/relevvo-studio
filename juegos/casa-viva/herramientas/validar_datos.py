#!/usr/bin/env python3
"""Valida los datos de contenido de Casa Viva antes de que lleguen al juego.

Revisa:
  - datos/catalogo.json: ids únicos, 10 variantes por ranura (una por estilo),
    precios positivos, habitantes y estilos conocidos.
  - datos/niveles/*.json: campos obligatorios, tablero rectangular, objetivos
    conocidos y, con --estricto, métricas del bot dentro del rango de su dificultad.
  - datos/remote_config_defaults.json: JSON válido con claves en snake_case.

Uso:  python3 herramientas/validar_datos.py [--estricto]
Sale con código 1 si encuentra errores (así el CI falla).
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"

RANGO_VICTORIA = {
    "normal": (0.70, 0.85),
    "dificil": (0.35, 0.50),
    "super_dificil": (0.20, 0.35),
}
OBJETIVOS = {"recolectar", "limpiar_polvo", "bajar_objetos", "romper_cajas"}
CAMPOS_NIVEL = {"id", "capitulo", "dificultad", "movimientos", "colores", "semilla", "tablero", "objetivos"}


def validar_catalogo(errores):
    catalogo = json.loads((DATOS / "catalogo.json").read_text(encoding="utf-8"))
    estilos = {e["id"] for e in catalogo["estilos"]}
    habitantes = set(catalogo["habitantes"])
    habitaciones = {h["id"] for h in catalogo["habitaciones"]}
    vistos = set()
    por_ranura = defaultdict(set)
    for o in catalogo["objetos"]:
        if o["id"] in vistos:
            errores.append(f"catálogo: id duplicado {o['id']}")
        vistos.add(o["id"])
        por_ranura[(o["habitacion"], o["categoria"])].add(o["estilo"])
        if o["estilo"] not in estilos:
            errores.append(f"catálogo: {o['id']} tiene estilo desconocido")
        if o["habitante"] not in habitantes:
            errores.append(f"catálogo: {o['id']} tiene habitante desconocido")
        if o["habitacion"] not in habitaciones:
            errores.append(f"catálogo: {o['id']} tiene habitación desconocida")
        if o["precio"] <= 0:
            errores.append(f"catálogo: {o['id']} tiene precio no positivo")
    for (hab, cat), estilos_ranura in por_ranura.items():
        if estilos_ranura != estilos:
            faltan = sorted(estilos - estilos_ranura)
            errores.append(f"catálogo: la ranura {hab}.{cat} no tiene las 10 variantes (faltan {faltan})")
    return len(catalogo["objetos"])


def validar_niveles(errores, estricto):
    archivos = sorted((DATOS / "niveles").glob("*.json"))
    for ruta in archivos:
        nivel = json.loads(ruta.read_text(encoding="utf-8"))
        nombre = ruta.name
        faltan = CAMPOS_NIVEL - set(nivel)
        if faltan:
            errores.append(f"{nombre}: faltan campos {sorted(faltan)}")
            continue
        if nivel["dificultad"] not in RANGO_VICTORIA:
            errores.append(f"{nombre}: dificultad desconocida '{nivel['dificultad']}'")
        anchos = {len(fila) for fila in nivel["tablero"]}
        if len(anchos) != 1 or anchos.pop() > 9 or len(nivel["tablero"]) > 9:
            errores.append(f"{nombre}: el tablero debe ser rectangular y de máximo 9×9")
        if not 3 <= nivel["colores"] <= 6:
            errores.append(f"{nombre}: colores debe estar entre 3 y 6")
        for objetivo in nivel["objetivos"]:
            if objetivo.get("tipo") not in OBJETIVOS:
                errores.append(f"{nombre}: objetivo desconocido {objetivo.get('tipo')}")
        polvo = sum(fila.count("P") for fila in nivel["tablero"])
        for objetivo in nivel["objetivos"]:
            if objetivo.get("tipo") == "limpiar_polvo" and objetivo.get("cantidad") != polvo:
                errores.append(f"{nombre}: limpiar_polvo pide {objetivo.get('cantidad')} pero el tablero tiene {polvo}")
        metricas = nivel.get("metricas_bot")
        if estricto:
            if not metricas:
                errores.append(f"{nombre}: sin metricas_bot (córrelo por el bot simulador)")
            else:
                minimo, maximo = RANGO_VICTORIA.get(nivel["dificultad"], (0, 1))
                tasa = metricas.get("tasa_victoria", -1)
                if not minimo <= tasa <= maximo:
                    errores.append(
                        f"{nombre}: tasa de victoria {tasa:.2f} fuera de rango "
                        f"{minimo:.2f}–{maximo:.2f} para '{nivel['dificultad']}'"
                    )
    return len(archivos)


def validar_remote_config(errores):
    valores = json.loads((DATOS / "remote_config_defaults.json").read_text(encoding="utf-8"))
    for clave in valores:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", clave):
            errores.append(f"remote config: clave '{clave}' no está en snake_case")
    return len(valores)


def main():
    estricto = "--estricto" in sys.argv
    errores = []
    n_obj = validar_catalogo(errores)
    n_niv = validar_niveles(errores, estricto)
    n_rc = validar_remote_config(errores)
    print(f"Catálogo: {n_obj} objetos · Niveles: {n_niv} · Remote Config: {n_rc} claves")
    if errores:
        print(f"\n{len(errores)} error(es):")
        for e in errores:
            print(f"  - {e}")
        sys.exit(1)
    print("Todo en orden.")


if __name__ == "__main__":
    main()
