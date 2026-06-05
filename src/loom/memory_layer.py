"""Memory Layer for Loom — Worlds That Remember You.

Each world stores state about the user's interactions:
- Which birds they've named
- Which benches they've sat on
- How many times they've visited
- Personalized details (anniversaries, favorite colors, etc.)

This is Loom's core differentiator: the world evolves around the user.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Memory:
    """A single memory fragment stored in the user's world."""
    key: str
    value: str
    category: str  # "place", "person", "routine", "preference", "interaction"
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "value": self.value,
            "category": self.category,
            "timestamp": self.timestamp,
        }


@dataclass
class UserProfile:
    """A user's personal memory profile."""
    user_id: str
    name: str = ""
    age: int = 75
    preferred_language: str = "en"
    favorite_color: str = "warm gold"
    important_dates: list[dict] = field(default_factory=list)
    # [{date: "1965-03-15", label: "Wedding anniversary", person: "Li Wei"}]
    memories: list[Memory] = field(default_factory=list)
    world_visits: dict[str, int] = field(default_factory=dict)
    named_elements: dict[str, str] = field(default_factory=dict)
    # {world_id: {element_id: name_given_by_user}}

    def add_memory(self, key: str, value: str, category: str):
        """Add a new memory, replacing any existing with the same key."""
        # Remove old memory with same key
        self.memories = [m for m in self.memories if m.key != key]
        self.memories.append(Memory(key=key, value=value, category=category))
        # Keep memory list manageable
        if len(self.memories) > 1000:
            self.memories = self.memories[-1000:]

    def get_memory(self, key: str) -> Optional[str]:
        """Retrieve a memory by key."""
        for m in reversed(self.memories):
            if m.key == key:
                return m.value
        return None

    def get_memories_by_category(self, category: str) -> list[Memory]:
        return [m for m in self.memories if m.category == category]

    def record_visit(self, world_id: str):
        self.world_visits[world_id] = self.world_visits.get(world_id, 0) + 1
        self.add_memory(
            f"visit_{world_id}",
            str(self.world_visits[world_id]),
            "interaction",
        )

    def name_element(self, world_id: str, element_id: str, name: str):
        """User names a bird, a tree, a bench."""
        key = f"{world_id}/{element_id}"
        self.named_elements[key] = name
        self.add_memory(f"named_{key}", name, "preference")


class MemoryWeaver:
    """Weaves user memories into world generation.

    Takes a user profile and a world, and injects personalized details:
    - On important dates, the world changes (sky color, flowers bloom)
    - Named elements persist and recognize the user
    - Visit count affects world evolution (flowers grow, trees get bigger)
    """

    def weave(self, world: "World", profile: UserProfile) -> "World":  # noqa: F821
        """Inject personal memories into a world."""
        from .world_engine import World

        world.visit_count = profile.world_visits.get(world.name, 0)

        # Apply visit-based evolution
        if world.visit_count > 5:
            world.mood = "familiar"
        if world.visit_count > 20:
            world.mood = "home"

        # Check for important dates
        today = time.strftime("%m-%d")
        for date_info in profile.important_dates:
            date_str = date_info.get("date", "")
            if date_str and date_str[5:] == today:  # MM-DD match
                world.mood = "special"
                # In production: change sky color, add special flowers
                break

        return world

    def generate_greeting(self, profile: UserProfile, world: "World") -> str:  # noqa: F821
        """Generate a personalized greeting when entering a world."""
        visit = world.visit_count
        name = profile.name or "Friend"

        if visit == 0:
            return f"Welcome, {name}. This world is new — explore at your own pace."
        elif visit == 1:
            return f"Welcome back, {name}. The garden missed you."
        elif visit < 5:
            return f"Hello again, {name}. Your {self._random_observation(world, profile)}"
        elif visit < 20:
            return f"Welcome home, {name}. It's your {visit}th visit. {self._random_observation(world, profile)}"
        else:
            return f"Home, {name}. Everything is exactly as you left it."

    def _random_observation(self, world, profile: UserProfile) -> str:
        """Generate a warm, personalized observation."""
        from .world_engine import Tile
        observations = []

        # Check for named elements
        if profile.named_elements:
            key = next(iter(profile.named_elements))
            name = profile.named_elements[key]
            observations.append(f"{name} is waiting for you.")

        # Theme-specific
        if world.theme.value == "garden":
            observations.append("the roses bloomed overnight.")
        elif world.theme.value == "forest":
            observations.append("a new family of birds arrived.")
        elif world.theme.value == "seaside":
            observations.append("the tide brought in beautiful shells.")
        elif world.theme.value == "village":
            observations.append("the morning light looks beautiful on the old street.")
        elif world.theme.value == "zen":
            observations.append("the stones are perfectly still today.")

        # Memory callback
        place_memories = profile.get_memories_by_category("place")
        if place_memories:
            recent = place_memories[-1]
            observations.append(f"this reminds me of {recent.value}.")

        import random
        return random.choice(observations) if observations else "everything is peaceful."


# Sample profiles for demo
def create_sample_profile() -> UserProfile:
    """Create a sample elderly user profile for demo."""
    profile = UserProfile(
        user_id="demo_001",
        name="Margaret",
        age=78,
        preferred_language="en",
        favorite_color="soft lavender",
        important_dates=[
            {"date": "1968-06-15", "label": "Wedding anniversary", "person": "Robert"},
            {"date": "1948-03-22", "label": "Robert's birthday", "person": "Robert"},
        ],
    )
    # Add some pre-existing memories
    profile.add_memory("favorite_bench", "the one under the old oak", "place")
    profile.add_memory("morning_routine", "visits the garden with tea at 7:30", "routine")
    profile.add_memory("first_pet", "a golden retriever named Sunny", "person")
    return profile


def save_profile(profile: UserProfile, filepath: str):
    """Save profile to JSON."""
    data = {
        "user_id": profile.user_id,
        "name": profile.name,
        "age": profile.age,
        "preferred_language": profile.preferred_language,
        "favorite_color": profile.favorite_color,
        "important_dates": profile.important_dates,
        "memories": [m.to_dict() for m in profile.memories],
        "world_visits": profile.world_visits,
        "named_elements": profile.named_elements,
    }
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def load_profile(filepath: str) -> UserProfile:
    """Load profile from JSON."""
    with open(filepath) as f:
        data = json.load(f)
    profile = UserProfile(
        user_id=data["user_id"],
        name=data.get("name", ""),
        age=data.get("age", 75),
        preferred_language=data.get("preferred_language", "en"),
        favorite_color=data.get("favorite_color", "warm gold"),
        important_dates=data.get("important_dates", []),
    )
    for m in data.get("memories", []):
        profile.memories.append(Memory(**m))
    profile.world_visits = data.get("world_visits", {})
    profile.named_elements = data.get("named_elements", {})
    return profile
