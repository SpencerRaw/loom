"""念念 NianNian — Interactive World Model Prototype.

Streamlit app demonstrating three modes:
  A. Photo → World (simulated generation)
  B. Explore Pre-Built Worlds
  C. Gentle Games
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import streamlit as st
import streamlit.components.v1 as components
import time
import random

from loom.world_engine import (
    WorldGenerator, WorldTheme, generate_photo_world,
    Tile, World, THEME_CONFIGS,
)
from loom.scenes import (
    generate_scene_library, SCENE_CATEGORIES, GENTLE_GAMES,
)
from loom.interaction import ElderlyVoiceRecognizer
from loom.memory_layer import (
    UserProfile, MemoryWeaver, create_sample_profile,
)


st.set_page_config(
    page_title="念念 — Worlds That Remember You",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Elderly-Accessible CSS ---
st.markdown("""
<style>
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    .niannian-title {
        font-size: 2.5rem;
        font-weight: 600;
        letter-spacing: -0.02em;
        color: #2d2d2d;
    }
    .niannian-subtitle {
        font-size: 1.1rem;
        color: #888;
        font-weight: 400;
    }
    .big-button {
        font-size: 1.3rem !important;
        padding: 1rem 2rem !important;
        border-radius: 16px !important;
        min-height: 60px !important;
    }
    .world-card {
        background: #f5f0e8;
        border-radius: 16px;
        padding: 1.2rem;
        cursor: pointer;
        transition: all 0.2s;
        border: 2px solid transparent;
    }
    .world-card:hover {
        border-color: #c4a882;
        transform: translateY(-2px);
    }
    .memory-whisper {
        background: linear-gradient(135deg, #fef5e7, #fdf0dc);
        border-left: 3px solid #c4a882;
        padding: 1rem 1.5rem;
        border-radius: 0 12px 12px 0;
        font-style: italic;
        color: #6b5e4a;
        margin: 1rem 0;
        font-size: 1.05rem;
    }
    .greeting-box {
        background: #faf6ef;
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        font-size: 1.2rem;
        color: #5a4a3a;
    }
</style>
""", unsafe_allow_html=True)


# --- Initialize Session State ---
if "profile" not in st.session_state:
    st.session_state.profile = create_sample_profile()
if "weaver" not in st.session_state:
    st.session_state.weaver = MemoryWeaver()
if "scene_library" not in st.session_state:
    st.session_state.scene_library = generate_scene_library()
if "current_world" not in st.session_state:
    st.session_state.current_world = None
if "active_game" not in st.session_state:
    st.session_state.active_game = None
if "generator" not in st.session_state:
    st.session_state.generator = WorldGenerator()
if "voice_recognizer" not in st.session_state:
    st.session_state.voice_recognizer = ElderlyVoiceRecognizer()
if "explorer_position" not in st.session_state:
    st.session_state.explorer_position = (15, 10)  # center of 30x20 world

profile = st.session_state.profile
weaver = st.session_state.weaver
scene_library = st.session_state.scene_library
generator = st.session_state.generator

# --- Sidebar ---
with st.sidebar:
    st.markdown("## 🧵 念念")
    st.caption("Worlds That Remember You")

    mode = st.radio(
        "Choose Mode",
        ["📸 Photo → World", "🌿 Explore Worlds", "🕊️ Gentle Games"],
        label_visibility="collapsed",
    )

    st.divider()

    # Profile
    with st.expander(f"👤 {profile.name}, {profile.age}", expanded=False):
        st.caption(f"Language: {profile.preferred_language}")
        st.caption(f"Favorite color: {profile.favorite_color}")
        if profile.important_dates:
            st.caption("Important dates:")
            for d in profile.important_dates:
                st.caption(f"  • {d['label']}: {d['date']}")
        if profile.world_visits:
            st.caption(f"Total visits: {sum(profile.world_visits.values())}")

    st.divider()
    st.caption("Prototype v0.1.0")
    st.caption("[GitHub](https://github.com/SpencerRaw/loom)")


# ============================================================
# WORLD RENDERER (shared HTML/JS component)
# ============================================================

def render_world_canvas(world: World, position: tuple[int, int] = None,
                        interactive: bool = True) -> str:
    """Generate HTML/JS canvas that renders a tile-based world."""
    if position is None:
        position = (world.width // 2, world.height // 2)

    cx, cy = position
    view_w, view_h = 15, 11  # viewport size in tiles

    # Get viewport
    half_w, half_h = view_w // 2, view_h // 2
    x0 = max(0, cx - half_w)
    y0 = max(0, cy - half_h)

    # Build tile data as JSON
    tiles_json = []
    interactive_tiles = []
    for y in range(y0, min(y0 + view_h, world.height)):
        for x in range(x0, min(x0 + view_w, world.width)):
            cell = world.grid[y][x]
            tiles_json.append({
                "x": x - x0, "y": y - y0,
                "emoji": cell.tile.emoji,
                "name": cell.tile.name,
                "r": cell.tile.rgb[0],
                "g": cell.tile.rgb[1],
                "b": cell.tile.rgb[2],
                "interactive": cell.interactive,
                "label": cell.interaction_label,
                "realX": x, "realY": y,
            })
            if cell.interactive:
                interactive_tiles.append({
                    "x": x - x0, "y": y - y0,
                    "label": cell.interaction_label,
                    "name": cell.tile.name,
                })

    tile_size = 52  # px — large tiles for elderly visibility

    html = f"""
    <div style="text-align:center; background:#f0ead6; border-radius:16px; padding:10px;
                border:2px solid #d4c5a0; max-width:820px; margin:0 auto;">
        <canvas id="niannianCanvas" width="{view_w * tile_size}" height="{view_h * tile_size}"
                style="cursor:pointer; border-radius:8px;"></canvas>
        <div style="margin-top:8px; color:#666; font-size:0.9rem;">
            👆 Tap to explore · ↩️ Swipe to move · 🗣️ Voice: "go to garden"
        </div>
        <div id="interactionHint" style="margin-top:6px; min-height:24px; color:#c47f3a;
                    font-weight:500; font-size:1rem;"></div>
    </div>
    <script>
    const tiles = {tiles_json};
    const interactiveTiles = {interactive_tiles};
    const tileSize = {tile_size};
    const viewW = {view_w};
    const viewH = {view_h};
    const worldName = "{world.name}";
    const worldMood = "{world.mood}";

    const canvas = document.getElementById('loomCanvas');
    const ctx = canvas.getContext('2d');
    const hint = document.getElementById('interactionHint');

    function draw() {{
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw background
        ctx.fillStyle = '#e8e0cc';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Draw tiles
        for (const t of tiles) {{
            const px = t.x * tileSize;
            const py = t.y * tileSize;

            // Tile background
            ctx.fillStyle = `rgb(${{t.r}},${{t.g}},${{t.b}})`;
            ctx.fillRect(px + 2, py + 2, tileSize - 4, tileSize - 4);

            // Subtle border
            ctx.strokeStyle = 'rgba(0,0,0,0.08)';
            ctx.lineWidth = 0.5;
            ctx.strokeRect(px + 2, py + 2, tileSize - 4, tileSize - 4);

            // Emoji
            ctx.font = `${Math.floor(tileSize * 0.55)}px sans-serif`;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(t.emoji, px + tileSize/2, py + tileSize/2);

            // Interactive glow
            if (t.interactive) {{
                ctx.strokeStyle = '#c47f3a';
                ctx.lineWidth = 2.5;
                ctx.setLineDash([4, 4]);
                ctx.strokeRect(px + 1, py + 1, tileSize - 2, tileSize - 2);
                ctx.setLineDash([]);
            }}
        }}
    }}

    canvas.addEventListener('mousemove', (e) => {{
        const rect = canvas.getBoundingClientRect();
        const mx = Math.floor((e.clientX - rect.left) / tileSize);
        const my = Math.floor((e.clientY - rect.top) / tileSize);

        let found = null;
        for (const t of tiles) {{
            if (t.x === mx && t.y === my && t.interactive) {{
                found = t;
                break;
            }}
        }}
        hint.textContent = found ? found.label : '';
        canvas.style.cursor = found ? 'pointer' : 'default';
    }});

    canvas.addEventListener('click', (e) => {{
        const rect = canvas.getBoundingClientRect();
        const mx = Math.floor((e.clientX - rect.left) / tileSize);
        const my = Math.floor((e.clientY - rect.top) / tileSize);

        for (const t of tiles) {{
            if (t.x === mx && t.y === my && t.interactive) {{
                hint.textContent = '✨ ' + t.label + '...';
                setTimeout(() => {{ hint.textContent = ''; }}, 2000);
                break;
            }}
        }}
    }});

    draw();
    </script>
    """
    return html


def render_minimap(world: World, position: tuple[int, int]) -> str:
    """Render a tiny minimap showing the full world."""
    cx, cy = position
    scale = 6  # px per tile
    w, h = world.width * scale, world.height * scale

    tiles_json = []
    for y in range(world.height):
        for x in range(world.width):
            cell = world.grid[y][x]
            tiles_json.append({
                "x": x, "y": y,
                "r": cell.tile.rgb[0], "g": cell.tile.rgb[1], "b": cell.tile.rgb[2],
            })

    html = f"""
    <div style="text-align:center;">
        <canvas id="minimap" width="{w}" height="{h}"
                style="border-radius:8px; border:1px solid #ccc; image-rendering:pixelated;"></canvas>
        <div style="color:#999;font-size:0.75rem;margin-top:4px;">
            {world.width}×{world.height} · {world.name}
        </div>
    </div>
    <script>
    const tiles = {tiles_json};
    const scale = {scale};
    const cx = {cx}, cy = {cy};
    const canvas = document.getElementById('minimap');
    const ctx = canvas.getContext('2d');

    for (const t of tiles) {{
        ctx.fillStyle = `rgb(${{t.r}},${{t.g}},${{t.b}})`;
        ctx.fillRect(t.x * scale, t.y * scale, scale, scale);
    }}

    // Viewport indicator
    ctx.strokeStyle = '#c47f3a';
    ctx.lineWidth = 2;
    const vw = 15, vh = 11;
    const vx = Math.max(0, cx - vw/2) * scale;
    const vy = Math.max(0, cy - vh/2) * scale;
    ctx.strokeRect(vx, vy, vw * scale, vh * scale);
    </script>
    """
    return html


# ============================================================
# MODE A: PHOTO → WORLD
# ============================================================
if mode == "📸 Photo → World":
    st.markdown('<p class="niannian-title">📸 Photo → World</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="niannian-subtitle">'
        'Upload a photo. 念念 weaves it into an explorable world.'
        '</p>',
        unsafe_allow_html=True,
    )

    # --- Marble API Status ---
    from loom.marble_api import _get_api_key
    api_key = _get_api_key()
    if api_key:
        st.success(f"🟢 World Labs API connected — Photo → 3D world generation active")
    else:
        st.info("💡 Tip: Set WORLDLABS_API_KEY in ~/.niannian/.env to enable AI world generation from photos.")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### 1. Upload a Photo")
        uploaded_file = st.file_uploader(
            "Choose a photo",
            type=["jpg", "jpeg", "png", "webp", "heic"],
            label_visibility="collapsed",
        )

        photo_desc = st.text_area(
            "Describe the photo (optional)",
            placeholder="e.g., My grandmother's garden with roses...",
            height=80,
            label_visibility="collapsed",
        )

        if uploaded_file is not None:
            st.image(uploaded_file, caption="Your photo", use_container_width=True)

        if st.button("🧵 Weave This World", type="primary", use_container_width=True):
            if uploaded_file is not None or photo_desc.strip():
                with st.spinner("念念 is weaving your world..."):
                    # Save uploaded file to temp
                    image_path = None
                    if uploaded_file is not None:
                        import tempfile
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
                            tmp.write(uploaded_file.getvalue())
                            image_path = tmp.name

                    # Generate world (with Marble API if image available)
                    world = generate_photo_world(
                        photo_desc or "A warm, peaceful scene",
                        seed=hash(photo_desc or "default") % 2**31,
                        image_path=image_path,
                    )
                    world = weaver.weave(world, profile)
                    profile.record_visit(world.name)
                    st.session_state.current_world = world
                    st.session_state.explorer_position = (world.width // 2, world.height // 2)

                    # Cleanup temp file
                    if image_path:
                        try:
                            os.unlink(image_path)
                        except OSError:
                            pass

                # Check if Marble world was attached
                marble_info = None
                for elem in world.interactive_elements:
                    if elem.get("type") == "marble_world":
                        marble_info = elem
                        break

                if marble_info:
                    st.success(f"✨ AI world generated: {world.name}")
                    st.markdown(f'<div class="memory-whisper">🔗 <a href="{marble_info["embed_url"]}" target="_blank">Open 3D world in Marble</a></div>', unsafe_allow_html=True)
                else:
                    st.success(f"World woven: {world.name} (procedural)")
            else:
                st.warning("Upload a photo or describe what you want to see.")

    with col2:
        st.markdown("### 2. Your Generated World")
        if st.session_state.current_world:
            world = st.session_state.current_world
            greeting = weaver.generate_greeting(profile, world)
            st.markdown(f'<div class="greeting-box">{greeting}</div>', unsafe_allow_html=True)

            # Navigation controls (large buttons)
            pos = st.session_state.explorer_position
            cx, cy = pos

            nav_cols = st.columns([1, 1, 1, 1, 1])
            with nav_cols[0]:
                if st.button("⬆️", key="up", help="Move up"):
                    cy = max(0, cy - 1)
                    st.session_state.explorer_position = (cx, cy)
            with nav_cols[1]:
                if st.button("⬅️", key="left", help="Move left"):
                    cx = max(0, cx - 1)
                    st.session_state.explorer_position = (cx, cy)
            with nav_cols[2]:
                st.caption(f"x:{cx} y:{cy}")
            with nav_cols[3]:
                if st.button("➡️", key="right", help="Move right"):
                    cx = min(world.width - 1, cx + 1)
                    st.session_state.explorer_position = (cx, cy)
            with nav_cols[4]:
                if st.button("⬇️", key="down", help="Move down"):
                    cy = min(world.height - 1, cy + 1)
                    st.session_state.explorer_position = (cy, cy)

            # Render world
            canvas_html = render_world_canvas(world, st.session_state.explorer_position)
            components.html(canvas_html, height=620)

            # Minimap
            with st.expander("🗺️ Full World Map"):
                minimap_html = render_minimap(world, st.session_state.explorer_position)
                components.html(minimap_html, height=world.height * 6 + 40)

            # Stats
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Visits", world.visit_count)
            with c2:
                st.metric("Theme", world.theme.value.title())
            with c3:
                st.metric("Mood", world.mood.title())
        else:
            st.info("Describe a photo on the left, then click 'Weave This World'.")


# ============================================================
# MODE B: EXPLORE PRE-BUILT WORLDS
# ============================================================
elif mode == "🌿 Explore Worlds":
    st.markdown('<p class="niannian-title">🌿 Explore Worlds</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="niannian-subtitle">'
        'Curated worlds, designed for calm and wonder.'
        '</p>',
        unsafe_allow_html=True,
    )

    # Show scene library by category
    for category, scene_names in SCENE_CATEGORIES.items():
        st.markdown(f"#### {category}")
        cols = st.columns(min(len(scene_names), 4))

        for i, scene_name in enumerate(scene_names):
            # Find the actual world
            world = None
            for w in scene_library:
                if w.name == scene_name:
                    world = w
                    break

            if world is None:
                continue

            with cols[i % len(cols)]:
                mood_emoji = {"peaceful": "☮️", "mysterious": "🌲", "calm": "🌊",
                              "nostalgic": "🏡", "lively": "🌼", "meditative": "🧘"}
                emoji = mood_emoji.get(world.mood, "🌍")

                st.markdown(f"""
                <div class="world-card">
                    <div style="font-size:2rem;">{emoji}</div>
                    <strong>{world.name}</strong><br>
                    <small style="color:#888;">{world.width}×{world.height} · {world.mood}</small>
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"Enter", key=f"enter_{scene_name}", use_container_width=True):
                    world = weaver.weave(world, profile)
                    profile.record_visit(world.name)
                    st.session_state.current_world = world
                    st.session_state.explorer_position = (world.width // 2, world.height // 2)
                    st.session_state.active_game = None
                    st.rerun()

    # Show current world if selected
    st.divider()
    if st.session_state.current_world:
        world = st.session_state.current_world

        greeting = weaver.generate_greeting(profile, world)
        st.markdown(f'<div class="greeting-box">{greeting}</div>', unsafe_allow_html=True)

        # World info
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Name", world.name)
        with c2:
            st.metric("Visits", world.visit_count)
        with c3:
            st.metric("Mood", world.mood.title())
        with c4:
            interactive_count = sum(1 for row in world.grid for cell in row if cell.interactive)
            st.metric("Interactive", interactive_count)

        # Navigation
        pos = st.session_state.explorer_position
        cx, cy = pos
        nav_cols = st.columns([1, 1, 1, 1, 1])
        with nav_cols[0]:
            if st.button("⬆️", key="exp_up"):
                cy = max(0, cy - 2)
                st.session_state.explorer_position = (cx, cy)
        with nav_cols[1]:
            if st.button("⬅️", key="exp_left"):
                cx = max(0, cx - 2)
                st.session_state.explorer_position = (cx, cy)
        with nav_cols[2]:
            st.caption(f"📍 ({cx}, {cy})")
        with nav_cols[3]:
            if st.button("➡️", key="exp_right"):
                cx = min(world.width - 1, cx + 2)
                st.session_state.explorer_position = (cx, cy)
        with nav_cols[4]:
            if st.button("⬇️", key="exp_down"):
                cy = min(world.height - 1, cy + 2)
                st.session_state.explorer_position = (cx, cy)

        # Render
        canvas_html = render_world_canvas(world, st.session_state.explorer_position)
        components.html(canvas_html, height=620)

        # Voice command input
        with st.expander("🗣️ Voice Command (type to simulate)", expanded=False):
            voice_text = st.text_input("Say something...", placeholder='"go to garden" or "look around"',
                                       label_visibility="collapsed")
            if voice_text:
                result = st.session_state.voice_recognizer.recognize(voice_text)
                if result.command:
                    st.success(f"Recognized: {result.command.value[1]}")
                    if result.command.value[0] == "go to" and result.target:
                        # Simulate going to target
                        st.info(f"Going to: {result.target}...")
                else:
                    st.caption("I didn't catch that. Try: 'go home', 'look around', 'help'")


# ============================================================
# MODE C: GENTLE GAMES
# ============================================================
elif mode == "🕊️ Gentle Games":
    st.markdown('<p class="niannian-title">🕊️ Gentle Games</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="niannian-subtitle">'
        'No timers. No fail states. Just gentle interaction.'
        '</p>',
        unsafe_allow_html=True,
    )

    # Game selection
    game_names = list(GENTLE_GAMES.keys())
    cols = st.columns(len(game_names))

    for i, game_name in enumerate(game_names):
        game = GENTLE_GAMES[game_name]
        emoji_map = {
            "Feed the Birds": "🐦",
            "Water the Garden": "🌻",
            "Sit and Watch": "🌊",
            "Stone Arranger": "🪨",
        }
        with cols[i]:
            st.markdown(f"""
            <div class="world-card" style="text-align:center;">
                <div style="font-size:2.5rem;">{emoji_map.get(game_name, '🎮')}</div>
                <strong>{game_name}</strong><br>
                <small style="color:#888;">{game['description'][:50]}...</small>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"Play", key=f"game_{game_name}", use_container_width=True):
                st.session_state.active_game = game_name
                gen = WorldGenerator(game["seed"])
                world = gen.generate(game["theme"], name=game_name)
                world = weaver.weave(world, profile)
                profile.record_visit(world.name)
                st.session_state.current_world = world
                st.session_state.explorer_position = (world.width // 2, world.height // 2)
                st.rerun()

    # Show active game
    if st.session_state.active_game and st.session_state.current_world:
        game = GENTLE_GAMES[st.session_state.active_game]
        world = st.session_state.current_world

        st.divider()
        st.markdown(f"### {st.session_state.active_game}")

        greeting = weaver.generate_greeting(profile, world)
        st.markdown(f'<div class="greeting-box">{greeting}</div>', unsafe_allow_html=True)

        # Interaction hint based on game type
        interaction_hints = {
            "tap_bird": "👆 Tap the birds to feed them!",
            "tap_flower": "👆 Tap the flowers to water them!",
            "tap_bench": "👆 Tap a bench to sit and watch the world.",
            "drag_stone": "👆 Tap stones to pick them up, tap again to place.",
        }

        hint = interaction_hints.get(game["interaction"], "👆 Tap to interact!")
        st.info(hint)

        # Render
        canvas_html = render_world_canvas(world, st.session_state.explorer_position)
        components.html(canvas_html, height=620)

        # Memory whisper
        visit = world.visit_count
        if visit > 1:
            whispers = [
                "The birds remember the sound of your footsteps.",
                "The flowers you watered last time are still blooming.",
                "This bench has been waiting for you.",
                "The stones are arranged exactly as you left them.",
            ]
            whisper = random.choice(whispers)
            st.markdown(f'<div class="memory-whisper">💭 {whisper}</div>', unsafe_allow_html=True)

        # Simple interaction counter
        c1, c2 = st.columns(2)
        with c1:
            st.metric("🌍 Visit #", world.visit_count)
        with c2:
            st.metric("✨ Interactive Spots",
                     sum(1 for row in world.grid for cell in row if cell.interactive))


# ============================================================
# FOOTER
# ============================================================
st.divider()
st.caption(
    "念念 v0.1 · Worlds That Remember You · "
    "[GitHub](https://github.com/SpencerRaw/loom) · "
    "Prototype — not for production use"
)
