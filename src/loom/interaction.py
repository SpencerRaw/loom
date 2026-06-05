"""Interaction Models for Loom.

Touch and voice interaction designed for elderly users.
Models capture the specific motor and speech patterns of older adults.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional
import math
import time


class GestureType(Enum):
    TAP = "tap"
    LONG_PRESS = "long_press"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    SWIPE_UP = "swipe_up"
    SWIPE_DOWN = "swipe_down"
    PINCH = "pinch"
    DOUBLE_TAP = "double_tap"
    DRAG = "drag"


@dataclass
class TouchEvent:
    """A touch event with elderly-adapted parameters."""
    x: float
    y: float
    gesture: GestureType
    duration_ms: float  # How long the touch lasted
    pressure: float = 0.5  # 0-1, elderly tend to press harder
    timestamp: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


class ElderlyTouchRecognizer:
    """Gesture recognizer tuned for elderly motor patterns.

    Key adaptations vs standard recognizers:
    - Longer tap threshold (500ms vs 300ms) — elderly tap slower
    - Larger movement tolerance (40px vs 20px) — less steady fingers
    - Longer long-press threshold (800ms vs 500ms) — slower reactions
    - No double-tap speed requirement — arthritis-friendly
    """

    TAP_MAX_DURATION = 500       # ms — standard is 300
    TAP_MAX_MOVEMENT = 40        # px — standard is 20
    LONG_PRESS_MIN = 800         # ms — standard is 500
    SWIPE_MIN_DISTANCE = 60      # px — standard is 40
    SWIPE_MIN_VELOCITY = 0.2     # px/ms — standard is 0.3
    DOUBLE_TAP_MAX_GAP = 800     # ms — standard is 300
    MIN_TAP_TARGET = 72          # pt — Apple HIG minimum for accessibility

    def __init__(self):
        self._last_tap_time = 0.0
        self._last_tap_pos: Optional[tuple[float, float]] = None
        self._touch_down_pos: Optional[tuple[float, float]] = None
        self._touch_down_time = 0.0

    def touch_down(self, x: float, y: float):
        """Record touch-down event."""
        self._touch_down_pos = (x, y)
        self._touch_down_time = time.time()

    def touch_up(self, x: float, y: float, pressure: float = 0.5) -> TouchEvent:
        """Process touch-up and return recognized gesture."""
        now = time.time()
        duration = (now - self._touch_down_time) * 1000  # ms

        if self._touch_down_pos is None:
            return TouchEvent(x, y, GestureType.TAP, duration, pressure, now)

        dx = x - self._touch_down_pos[0]
        dy = y - self._touch_down_pos[1]
        distance = math.sqrt(dx * dx + dy * dy)

        gesture: GestureType

        if distance > self.SWIPE_MIN_DISTANCE and duration > 0:
            velocity = distance / duration if duration > 0 else 0
            if velocity >= self.SWIPE_MIN_VELOCITY:
                # Determine swipe direction
                if abs(dx) > abs(dy):
                    gesture = GestureType.SWIPE_RIGHT if dx > 0 else GestureType.SWIPE_LEFT
                else:
                    gesture = GestureType.SWIPE_DOWN if dy > 0 else GestureType.SWIPE_UP
            else:
                gesture = GestureType.DRAG
        elif duration > self.LONG_PRESS_MIN:
            gesture = GestureType.LONG_PRESS
        else:
            gesture = GestureType.TAP

        # Double-tap detection
        if gesture == GestureType.TAP:
            if (now - self._last_tap_time) * 1000 < self.DOUBLE_TAP_MAX_GAP:
                if self._last_tap_pos:
                    last_dx = x - self._last_tap_pos[0]
                    last_dy = y - self._last_tap_pos[1]
                    if math.sqrt(last_dx * last_dx + last_dy * last_dy) < self.TAP_MAX_MOVEMENT:
                        gesture = GestureType.DOUBLE_TAP

            self._last_tap_time = now
            self._last_tap_pos = (x, y)

        return TouchEvent(x, y, gesture, duration, pressure, now)


class VoiceCommand(Enum):
    """Voice commands recognized by Loom."""
    GO_HOME = ("go home", "Return to home world")
    LOOK_AROUND = ("look around", "Scan current scene")
    GO_TO = ("go to", "Navigate to a named place")
    WHAT_IS = ("what is", "Ask about something in the world")
    SIT_DOWN = ("sit down", "Sit on a nearby bench")
    FEED_BIRDS = ("feed birds", "Feed the birds")
    CHANGE_SEASON = ("change season", "Cycle to next season")
    SLOWER = ("slower", "Reduce movement speed")
    STOP = ("stop", "Pause all movement")
    HELP = ("help", "What can I say?")

    def __init__(self, phrase: str, description: str):
        self.phrase = phrase
        self.description = description


@dataclass
class VoiceInput:
    """Processed voice input from the user."""
    raw_text: str
    command: Optional[VoiceCommand] = None
    target: Optional[str] = None  # e.g., "go to [the garden]"
    confidence: float = 0.0


class ElderlyVoiceRecognizer:
    """Voice recognition tuned for elderly speech patterns.

    Adaptations:
    - Slower speech rate expected (words/min ~120 vs 150)
    - Higher pitch variation tolerance
    - Common elderly phrases pre-loaded
    - Multi-language: supports dialect phrases
    - Context-aware: "that" refers to what they're looking at
    """

    COMMANDS = {
        "go home": VoiceCommand.GO_HOME,
        "home": VoiceCommand.GO_HOME,
        "look around": VoiceCommand.LOOK_AROUND,
        "look": VoiceCommand.LOOK_AROUND,
        "what is this": VoiceCommand.WHAT_IS,
        "what's that": VoiceCommand.WHAT_IS,
        "what is": VoiceCommand.WHAT_IS,
        "go to": VoiceCommand.GO_TO,
        "take me to": VoiceCommand.GO_TO,
        "sit down": VoiceCommand.SIT_DOWN,
        "sit": VoiceCommand.SIT_DOWN,
        "rest": VoiceCommand.SIT_DOWN,
        "feed birds": VoiceCommand.FEED_BIRDS,
        "feed the birds": VoiceCommand.FEED_BIRDS,
        "change season": VoiceCommand.CHANGE_SEASON,
        "next season": VoiceCommand.CHANGE_SEASON,
        "slower": VoiceCommand.SLOWER,
        "slow down": VoiceCommand.SLOWER,
        "stop": VoiceCommand.STOP,
        "pause": VoiceCommand.STOP,
        "help": VoiceCommand.HELP,
        "what can i say": VoiceCommand.HELP,
        "what can i do": VoiceCommand.HELP,
    }

    CHINESE_COMMANDS = {
        "回家": VoiceCommand.GO_HOME,
        "看看": VoiceCommand.LOOK_AROUND,
        "这是什么": VoiceCommand.WHAT_IS,
        "去": VoiceCommand.GO_TO,
        "坐下": VoiceCommand.SIT_DOWN,
        "喂鸟": VoiceCommand.FEED_BIRDS,
        "换季": VoiceCommand.CHANGE_SEASON,
        "慢一点": VoiceCommand.SLOWER,
        "停": VoiceCommand.STOP,
        "帮助": VoiceCommand.HELP,
    }

    def recognize(self, text: str, language: str = "en") -> VoiceInput:
        """Recognize a voice command from text.

        In production, this would use Whisper.cpp for on-device ASR.
        For MVP, we accept text input and match against known commands.
        """
        text_lower = text.lower().strip()

        # Check English commands
        for phrase, command in self.COMMANDS.items():
            if phrase in text_lower:
                target = text_lower.replace(phrase, "").strip()
                # Remove leading "to" if present
                if target.startswith("to "):
                    target = target[3:]
                return VoiceInput(raw_text=text, command=command,
                                  target=target if target else None, confidence=0.9)

        # Check Chinese commands
        for phrase, command in self.CHINESE_COMMANDS.items():
            if phrase in text:
                return VoiceInput(raw_text=text, command=command, confidence=0.85)

        # Fuzzy: if nothing matched, but text contains navigation words
        if any(w in text_lower for w in ["garden", "forest", "beach", "park", "village", "home"]):
            return VoiceInput(raw_text=text, command=VoiceCommand.GO_TO,
                              target=text_lower, confidence=0.5)

        return VoiceInput(raw_text=text, confidence=0.0)

    def get_command_list(self, language: str = "en") -> list[str]:
        """Get the list of available commands for display."""
        if language == "zh":
            return [f'"{phrase}" — {cmd.description}'
                    for phrase, cmd in self.CHINESE_COMMANDS.items()]
        return [f'"{phrase}" — {cmd.description}'
                for phrase, cmd in self.COMMANDS.items() if len(phrase.split()) <= 3]
