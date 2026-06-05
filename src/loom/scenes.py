"""Pre-built Scene Library for Loom.

Curated, hand-designed worlds that ship with the app.
These are the worlds grandma sees on day one — no generation needed.
"""

from __future__ import annotations

from .world_engine import World, WorldTheme, WorldGenerator


# Seed values that produce consistently nice worlds
CURATED_SEEDS = {
    "Morning Garden":      (WorldTheme.GARDEN,  42),
    "Old Oak Forest":      (WorldTheme.FOREST,  137),
    "Sunset Beach":        (WorldTheme.SEASIDE, 256),
    "Grandma's Village":   (WorldTheme.VILLAGE, 789),
    "Central Park":        (WorldTheme.PARK,    101),
    "Zen Stone Garden":    (WorldTheme.ZEN,     555),
    "Rainy Day Garden":    (WorldTheme.GARDEN,  867),
    "Cherry Blossom Path": (WorldTheme.PARK,    333),
    "Childhood Street":    (WorldTheme.VILLAGE, 444),
    "Quiet Forest Pond":   (WorldTheme.FOREST,  666),
    "Coastal Walk":        (WorldTheme.SEASIDE, 777),
    "Temple Grounds":      (WorldTheme.ZEN,     888),
}


def generate_scene_library() -> list[World]:
    """Generate the full pre-built scene library."""
    worlds = []
    gen = WorldGenerator()
    for name, (theme, seed) in CURATED_SEEDS.items():
        gen.seed = seed
        gen.rng.seed(seed)
        world = gen.generate(theme, name=name)
        worlds.append(world)
    return worlds


# Scene categories for UI organization
SCENE_CATEGORIES = {
    "🌿 Nature & Gardens": [
        "Morning Garden", "Rainy Day Garden", "Cherry Blossom Path",
        "Central Park", "Quiet Forest Pond",
    ],
    "🏡 Nostalgia": [
        "Grandma's Village", "Childhood Street",
    ],
    "🌊 Water & Coast": [
        "Sunset Beach", "Coastal Walk",
    ],
    "🧘 Calm & Meditation": [
        "Zen Stone Garden", "Temple Grounds",
    ],
    "🌲 Forests": [
        "Old Oak Forest",
    ],
}

# Gentle game presets
GENTLE_GAMES = {
    "Feed the Birds": {
        "theme": WorldTheme.PARK,
        "seed": 999,
        "description": "Tap the birds to feed them. They'll remember you and come back.",
        "interaction": "tap_bird",
    },
    "Water the Garden": {
        "theme": WorldTheme.GARDEN,
        "seed": 111,
        "description": "Tap the flowers to water them. Watch them bloom.",
        "interaction": "tap_flower",
    },
    "Sit and Watch": {
        "theme": WorldTheme.SEASIDE,
        "seed": 222,
        "description": "Find a bench and watch the waves. The tide changes with real time.",
        "interaction": "tap_bench",
    },
    "Stone Arranger": {
        "theme": WorldTheme.ZEN,
        "seed": 333,
        "description": "Swipe to arrange stones in the Zen garden. No wrong arrangement.",
        "interaction": "drag_stone",
    },
}
