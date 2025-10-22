# -*- coding: utf-8 -*-
"""
Ejercicio 3: Recomendador de películas con árbol de géneros y subgéneros.
- Construye un árbol (género -> subgénero -> ... -> películas).
- Calcula recomendaciones en función del perfil del usuario.
- Usa recorrido del árbol + un pequeño scoring por coincidencias.

Ejecuta:
    python ej3_recomendador_peliculas.py
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple


@dataclass
class Movie:
    title: str
    year: int
    tags: Set[str]  # ej: {"robots","espacio","familia"}


@dataclass
class GenreNode:
    name: str
    children: Dict[str, "GenreNode"] = field(default_factory=dict)
    movies: List[Movie] = field(default_factory=list)

    def add_child(self, name: str) -> "GenreNode":
        if name not in self.children:
            self.children[name] = GenreNode(name)
        return self.children[name]

    def add_movie(self, movie: Movie):
        self.movies.append(movie)

    def find_path(self, path: List[str]) -> "GenreNode":
        node = self
        for p in path:
            node = node.add_child(p)
        return node


def build_sample_tree() -> GenreNode:
    """Crea un árbol de ejemplo con géneros/subgéneros y películas."""
    root = GenreNode("root")

    # Acción
    acc = root.add_child("Acción")
    acc_espionaje = acc.add_child("Espionaje")
    acc_superheroes = acc.add_child("Superhéroes")

    acc_espionaje.add_movie(Movie("Operación Fantasma", 2011, {"espionaje", "misión", "equipo"}))
    acc_espionaje.add_movie(Movie("Sombra Doble", 2016, {"espionaje", "traición"}))
    acc_superheroes.add_movie(Movie("Vértigo Azul", 2018, {"superhéroes", "origen"}))

    # Ciencia ficción
    scifi = root.add_child("Ciencia ficción")
    scifi_espacio = scifi.add_child("Espacio")
    scifi_robots = scifi.add_child("Robots")

    scifi_espacio.add_movie(Movie("Órbita Final", 2019, {"espacio", "familia"}))
    scifi_robots.add_movie(Movie("Acero Vivo", 2011, {"robots", "deporte"}))
    scifi_robots.add_movie(Movie("El Despertar Sintético", 2022, {"robots", "IA", "ética"}))

    # Comedia
    com = root.add_child("Comedia")
    com_rom = com.add_child("Romántica")
    com_fam = com.add_child("Familiar")

    com_rom.add_movie(Movie("Amor con Paréntesis", 2020, {"romance", "universidad"}))
    com_fam.add_movie(Movie("Los Vecinos Ruidosos", 2017, {"barrio", "familia"}))

    # Drama
    dra = root.add_child("Drama")
    dra_hist = dra.add_child("Histórico")
    dra_crimen = dra.add_child("Crimen")

    dra_hist.add_movie(Movie("Hilos de Libertad", 2007, {"historia", "biografía"}))
    dra_crimen.add_movie(Movie("Cenizas y Ley", 2014, {"tribunales", "crimen"}))

    return root


def recommend(
    root: GenreNode,
    preferred_genres: List[List[str]],  # rutas de géneros preferidas (e.g., ["Ciencia ficción","Robots"])
    disliked_genres: Set[str],
    include_tags: Set[str],
    exclude_tags: Set[str],
    min_year: int = 0,
    top_n: int = 5,
) -> List[Tuple[float, Movie, List[str]]]:
    """
    Recorre el árbol y puntúa películas:
    - +3 por coincidencia de género de nivel 1
    - +2 por coincidencia de subgénero (nivel 2)
    - +1 por cada tag incluido
    - -inf si cae en género o tag prohibido
    - Penaliza si year < min_year
    """
    results: List[Tuple[float, Movie, List[str]]] = []

    # Prepara rutas preferidas (listas de nombres) y un set de géneros rechazados
    preferred_paths = preferred_genres
    disliked = set(disliked_genres)

    def dfs(node: GenreNode, path: List[str]):
        # Si en esta ruta hay algún género rechazado, no seguir
        if any(p in disliked for p in path):
            return

        # Puntuar películas del nodo actual
        for m in node.movies:
            if any(t in exclude_tags for t in m.tags):
                continue
            if m.year < min_year:
                continue

            # Scoring base por ruta preferida
            score = 0.0
            for pref in preferred_paths:
                # Coincidencias por nivel (robusto ante rutas parciales)
                if len(pref) >= 1 and len(path) >= 1 and pref[0] == path[0]:
                    score += 3
                if len(pref) >= 2 and len(path) >= 2 and pref[:2] == path[:2]:
                    score += 2

            # Tags pedidos suman
            score += sum(1.0 for t in include_tags if t in m.tags)

            results.append((score, m, list(path)))

        # Recorrer hijos
        for name, child in node.children.items():
            dfs(child, path + [name])

    dfs(root, [])

    # Ordenar por score y año como desempate
    results.sort(key=lambda x: (x[0], x[1].year), reverse=True)
    return results[:top_n]


def pretty_print(recs: List[Tuple[float, Movie, List[str]]]):
    for score, m, path in recs:
        ruta = " > ".join(path) if path else "(sin ruta)"
        print(f"{m.title} ({m.year})  | ruta: {ruta}  | tags: {sorted(m.tags)}  | score={score:.1f}")


if __name__ == "__main__":
    tree = build_sample_tree()

    perfil = {
        "preferred_genres": [
            ["Ciencia ficción", "Robots"],
            ["Acción", "Espionaje"],
        ],
        "disliked_genres": {"Drama"},        # evita dramas
        "include_tags": {"IA", "espacio"},   # preferencia por estos temas
        "exclude_tags": set(),               # tags a excluir totalmente
        "min_year": 2010,
        "top_n": 7,
    }

    recomendaciones = recommend(
        tree,
        preferred_genres=perfil["preferred_genres"],
        disliked_genres=perfil["disliked_genres"],
        include_tags=perfil["include_tags"],
        exclude_tags=perfil["exclude_tags"],
        min_year=perfil["min_year"],
        top_n=perfil["top_n"],
    )

    print("=== Recomendaciones ===")
    pretty_print(recomendaciones)
