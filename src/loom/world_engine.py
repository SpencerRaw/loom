"""Procedural World Generation for 念念.

Generates tile-based explorable worlds from simple parameters.
Each world is a 2D grid with terrain, objects, and interactive elements.

For MVP: tile-based procedural generation.
Production: would be replaced by diffusion-based world model (Genie/Gen style).
"""

from __future__ import annotations

import random
import math
import os
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Tile(Enum):
    """Terrain and object tiles."""
    # Terrain
    GRASS = ("🟩", "grass", (124, 170, 94))
    DIRT = ("🟫", "dirt", (160, 130, 90))
    WATER = ("🟦", "water", (100, 150, 220))
    SAND = ("🟨", "sand", (230, 210, 160))
    STONE = ("⬜", "stone", (180, 180, 180))
    FLOWER = ("🌼", "flower", (255, 220, 100))
    # Objects
    TREE = ("🌳", "tree", (60, 140, 60))
    BUSH = ("🌿", "bush", (80, 160, 80))
    HOUSE = ("🏠", "house", (200, 160, 120))
    BENCH = ("🪑", "bench", (160, 120, 80))
    BIRD = ("🐦", "bird", (200, 180, 100))
    POND = ("💧", "pond", (80, 160, 220))
    PATH = ("🟫", "path", (190, 170, 140))
    FENCE = ("🚧", "fence", (140, 120, 100))

    def __init__(self, emoji: str, name: str, rgb: tuple[int, int, int]):
        self.emoji = emoji
        self.name = name
        self.rgb = rgb


class WorldTheme(Enum):
    """Pre-defined world themes."""
    GARDEN = "garden"
    FOREST = "forest"
    SEASIDE = "seaside"
    VILLAGE = "village"
    PARK = "park"
    ZEN = "zen"


THEME_CONFIGS = {
    WorldTheme.GARDEN: {
        "terrain_weights": {Tile.GRASS: 0.7, Tile.DIRT: 0.1, Tile.PATH: 0.15, Tile.FLOWER: 0.05},
        "object_density": 0.12,
        "objects": [Tile.TREE, Tile.BUSH, Tile.FLOWER, Tile.BENCH, Tile.BIRD, Tile.FENCE],
        "object_weights": [0.15, 0.25, 0.35, 0.10, 0.05, 0.10],
        "water_chance": 0.03,
        "mood": "peaceful",
        "palette": "warm",
    },
    WorldTheme.FOREST: {
        "terrain_weights": {Tile.GRASS: 0.4, Tile.DIRT: 0.3, Tile.STONE: 0.1, Tile.FLOWER: 0.05, Tile.PATH: 0.15},
        "object_density": 0.18,
        "objects": [Tile.TREE, Tile.BUSH, Tile.BIRD, Tile.STONE],
        "object_weights": [0.45, 0.30, 0.10, 0.15],
        "water_chance": 0.02,
        "mood": "mysterious",
        "palette": "cool",
    },
    WorldTheme.SEASIDE: {
        "terrain_weights": {Tile.SAND: 0.5, Tile.GRASS: 0.2, Tile.WATER: 0.2, Tile.STONE: 0.05, Tile.FLOWER: 0.05},
        "object_density": 0.06,
        "objects": [Tile.BENCH, Tile.BIRD, Tile.BUSH],
        "object_weights": [0.4, 0.35, 0.25],
        "water_chance": 0.35,
        "mood": "calm",
        "palette": "cool",
    },
    WorldTheme.VILLAGE: {
        "terrain_weights": {Tile.GRASS: 0.3, Tile.PATH: 0.3, Tile.DIRT: 0.2, Tile.FLOWER: 0.1, Tile.STONE: 0.1},
        "object_density": 0.14,
        "objects": [Tile.HOUSE, Tile.TREE, Tile.BENCH, Tile.FENCE, Tile.BUSH, Tile.FLOWER],
        "object_weights": [0.15, 0.20, 0.15, 0.15, 0.20, 0.15],
        "water_chance": 0.05,
        "mood": "nostalgic",
        "palette": "warm",
    },
    WorldTheme.PARK: {
        "terrain_weights": {Tile.GRASS: 0.55, Tile.PATH: 0.25, Tile.DIRT: 0.1, Tile.FLOWER: 0.1},
        "object_density": 0.10,
        "objects": [Tile.TREE, Tile.BENCH, Tile.BIRD, Tile.BUSH, Tile.FLOWER],
        "object_weights": [0.25, 0.25, 0.15, 0.20, 0.15],
        "water_chance": 0.08,
        "mood": "lively",
        "palette": "warm",
    },
    WorldTheme.ZEN: {
        "terrain_weights": {Tile.SAND: 0.5, Tile.STONE: 0.3, Tile.GRASS: 0.15, Tile.PATH: 0.05},
        "object_density": 0.05,
        "objects": [Tile.STONE, Tile.TREE, Tile.BUSH],
        "object_weights": [0.5, 0.3, 0.2],
        "water_chance": 0.02,
        "mood": "meditative",
        "palette": "neutral",
    },
}


@dataclass
class WorldCell:
    """A single cell in the world grid."""
    tile: Tile
    x: int
    y: int
    interactive: bool = False
    interaction_label: str = ""
    custom_color: Optional[tuple[int, int, int]] = None


@dataclass
class World:
    """A generated explorable world."""
    width: int
    height: int
    theme: WorldTheme
    grid: list[list[WorldCell]]
    seed: int
    name: str = "Untitled World"
    mood: str = "peaceful"
    interactive_elements: list[dict] = field(default_factory=list)
    visit_count: int = 0

    def get_cell(self, x: int, y: int) -> Optional[WorldCell]:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def get_viewport(self, center_x: int, center_y: int, view_w: int, view_h: int) -> list[list[WorldCell]]:
        """Get a viewport-sized slice of the world centered on (cx, cy)."""
        half_w, half_h = view_w // 2, view_h // 2
        x0 = max(0, center_x - half_w)
        y0 = max(0, center_y - half_h)
        x1 = min(self.width, x0 + view_w)
        y1 = min(self.height, y0 + view_h)

        viewport = []
        for y in range(y0, y1):
            row = []
            for x in range(x0, x1):
                row.append(self.grid[y][x])
            viewport.append(row)
        return viewport


class WorldGenerator:
    """Procedural world generator for 念念.

    Uses layered noise, cellular automata, and theme-based object placement
    to generate warm, natural-feeling tile-based worlds.
    """

    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 2**31)
        self.rng = random.Random(self.seed)

    def _weighted_choice(self, items: list, weights: list[float]):
        return self.rng.choices(items, weights=weights, k=1)[0]

    def _simple_noise(self, x: int, y: int, scale: float = 8.0) -> float:
        """Generate pseudo-noise value for terrain variation."""
        # Hash-based noise (not Perlin, but sufficient for MVP)
        h = (x * 1619 + y * 31337 + self.seed * 7907) % 2147483647
        h = (h * 16807) % 2147483647
        return (h / 2147483647) * 2 - 1

    def generate(self, theme: WorldTheme, width: int = 30, height: int = 20,
                 name: str = "") -> World:
        """Generate a world with the given theme and dimensions."""
        config = THEME_CONFIGS[theme]

        # Convert terrain weight dict to ordered lists
        terrain_tiles = list(config["terrain_weights"].keys())
        terrain_weights = [config["terrain_weights"][t] for t in terrain_tiles]

        grid: list[list[WorldCell]] = []
        interactive_elements: list[dict] = []

        for y in range(height):
            row: list[WorldCell] = []
            for x in range(width):
                # Base terrain with noise variation
                noise_val = self._simple_noise(x, y, scale=6.0)

                # Modify weights based on position + noise
                # Water clusters near edges or low-noise areas
                tile_type = self._weighted_choice(terrain_tiles, terrain_weights)

                # Override for water bodies (clustered)
                if noise_val < -0.6 and self.rng.random() < config["water_chance"] * 3:
                    tile_type = Tile.WATER

                cell = WorldCell(tile=tile_type, x=x, y=y)
                row.append(cell)
            grid.append(row)

        # Post-process: water clustering (simple cellular automata)
        for _ in range(2):
            new_grid = [[WorldCell(tile=cell.tile, x=cell.x, y=cell.y) for cell in row] for row in grid]
            for y in range(height):
                for x in range(width):
                    water_neighbors = 0
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < width and 0 <= ny < height:
                                if grid[ny][nx].tile == Tile.WATER:
                                    water_neighbors += 1
                    if grid[y][x].tile == Tile.WATER and water_neighbors < 2:
                        new_grid[y][x] = WorldCell(tile=terrain_tiles[0], x=x, y=y)
                    elif grid[y][x].tile != Tile.WATER and water_neighbors >= 4:
                        new_grid[y][x] = WorldCell(tile=Tile.WATER, x=x, y=y)
            grid = new_grid

        # Place objects
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                if cell.tile == Tile.WATER:
                    continue
                if self.rng.random() < config["object_density"]:
                    obj = self._weighted_choice(config["objects"], config["object_weights"])
                    cell.tile = obj

                    # Make certain objects interactive
                    if obj in (Tile.BIRD, Tile.BENCH, Tile.FLOWER, Tile.TREE):
                        cell.interactive = True
                        labels = {
                            Tile.BIRD: "Tap to feed",
                            Tile.BENCH: "Sit and rest",
                            Tile.FLOWER: "Smell the flower",
                            Tile.TREE: "Look at the tree",
                        }
                        cell.interaction_label = labels.get(obj, "Interact")

                    if obj == Tile.BIRD:
                        interactive_elements.append({
                            "type": "bird",
                            "x": x, "y": y,
                            "name": self._random_bird_name(),
                            "fed_count": 0,
                        })
                    elif obj == Tile.BENCH:
                        interactive_elements.append({
                            "type": "bench",
                            "x": x, "y": y,
                            "message": self._random_bench_message(),
                        })

        # Create paths connecting key objects
        self._add_paths(grid, width, height)

        world = World(
            width=width, height=height, theme=theme,
            grid=grid, seed=self.seed,
            name=name or f"{theme.value.title()} #{self.seed % 1000}",
            mood=config["mood"],
            interactive_elements=interactive_elements,
        )
        return world

    def _add_paths(self, grid: list[list[WorldCell]], width: int, height: int):
        """Add simple paths connecting benches and houses."""
        key_positions = []
        for y in range(height):
            for x in range(width):
                if grid[y][x].tile in (Tile.BENCH, Tile.HOUSE):
                    key_positions.append((x, y))

        for i in range(len(key_positions) - 1):
            x1, y1 = key_positions[i]
            x2, y2 = key_positions[i + 1]
            # Simple Bresenham-like path
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)
            sx = 1 if x1 < x2 else -1
            sy = 1 if y1 < y2 else -1
            err = dx - dy
            cx, cy = x1, y1
            while cx != x2 or cy != y2:
                if 0 <= cx < width and 0 <= cy < height:
                    if grid[cy][cx].tile not in (Tile.WATER, Tile.HOUSE, Tile.BENCH):
                        grid[cy][cx] = WorldCell(tile=Tile.PATH, x=cx, y=cy)
                e2 = 2 * err
                if e2 > -dy:
                    err -= dy
                    cx += sx
                if e2 < dx:
                    err += dx
                    cy += sy

    def _random_bird_name(self) -> str:
        return self.rng.choice([
            "Chirpy", "Robin", "Sky", "Pip", "Sunny",
            "Feather", "Peep", "Blue", "Willow", "Dawn",
        ])

    def _random_bench_message(self) -> str:
        return self.rng.choice([
            "Rest here for a while.",
            "A good place to watch the birds.",
            "The sun feels warm on this bench.",
            "You sat here last Tuesday.",
            "The garden looks beautiful from here.",
        ])


def generate_photo_world(photo_description: str, seed: Optional[int] = None,
                         image_path: Optional[str] = None) -> World:
    """Generate a world from a photo or description.

    Two-tier strategy:
    1. If image_path provided + Marble API key available, use World Labs API
    2. Otherwise, fall back to procedural keyword-matching generation

    Args:
        photo_description: User's description of the photo
        seed: Random seed for reproducibility
        image_path: Optional path to the uploaded image file

    Returns:
        A World object (either from Marble or procedural fallback)
    """
    from .marble_api import get_client, GeneratedWorld
    from dataclasses import replace

    # Try Marble API if we have an image
    marble_world = None
    if image_path and os.path.exists(image_path):
        try:
            client = get_client()
            op = client.generate_from_image_file(
                image_path=image_path,
                text_prompt=photo_description,
                display_name=f"Photo: {photo_description[:40]}",
            )
            client.wait_for_completion(op)
            marble_world = client.get_world(op.world_id) if op.world_id else None
        except Exception as e:
            # Silently fall back to procedural generation
            pass

    # If Marble succeeded, wrap the result in our World model
    if marble_world:
        # Generate a matching procedural world as the exploration layer
        # (the Marble world is rendered separately via embed_url)
        description_lower = photo_description.lower()
        if any(w in description_lower for w in ["garden", "flower", "plant", "yard"]):
            theme = WorldTheme.GARDEN
        elif any(w in description_lower for w in ["forest", "tree", "wood", "woods"]):
            theme = WorldTheme.FOREST
        elif any(w in description_lower for w in ["sea", "beach", "ocean", "coast"]):
            theme = WorldTheme.SEASIDE
        elif any(w in description_lower for w in ["village", "street", "town", "home"]):
            theme = WorldTheme.VILLAGE
        else:
            theme = WorldTheme.GARDEN

        gen = WorldGenerator(seed)
        world = gen.generate(theme, name=f"Photo: {photo_description[:30]}")
        # Attach the Marble world data
        world.interactive_elements.append({
            "type": "marble_world",
            "world_id": marble_world.id,
            "embed_url": marble_world.embed_url,
            "name": marble_world.name,
        })
        return world

    # Fallback: keyword matching (original behavior)
    description_lower = photo_description.lower()

    if any(w in description_lower for w in ["garden", "flower", "plant", "yard"]):
        theme = WorldTheme.GARDEN
    elif any(w in description_lower for w in ["forest", "tree", "wood", "woods"]):
        theme = WorldTheme.FOREST
    elif any(w in description_lower for w in ["sea", "beach", "ocean", "coast", "shore"]):
        theme = WorldTheme.SEASIDE
    elif any(w in description_lower for w in ["village", "street", "town", "home", "house"]):
        theme = WorldTheme.VILLAGE
    elif any(w in description_lower for w in ["park", "bench", "walk"]):
        theme = WorldTheme.PARK
    elif any(w in description_lower for w in ["zen", "peace", "quiet", "calm", "meditate"]):
        theme = WorldTheme.ZEN
    else:
        theme = WorldTheme.GARDEN

    gen = WorldGenerator(seed)
    world = gen.generate(theme, name=f"From your photo: {photo_description[:30]}")

    if "bird" in description_lower and world.interactive_elements:
        for elem in world.interactive_elements:
            if elem["type"] == "bird":
                elem["name"] = "Your bird"
                elem["special"] = True
                break

    return world
