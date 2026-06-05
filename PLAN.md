# 念念 NianNian — Product Plan

> **Tagline**: Worlds that remember you.
> **Status**: Concept / MVP (pre-seed)
> **Last updated**: 2026-06-05

---

## 1. Thesis

The elderly are locked out of the digital world. Apps are designed for 25-year-olds, not 75-year-olds. VR headsets are heavy. Game controllers are intimidating. Meanwhile, loneliness is an epidemic and cognitive decline a ticking clock.

**But AI world models change everything.**

Google's Genie, DeepMind's Gen, and the emerging class of generative world models can turn a single image into an explorable interactive environment. What if that technology wasn't used to build the next Fortnite — but to build worlds for your grandmother?

**念念 (NianNian)** is an AI-native app for the elderly. Point your phone at a photo, a window, or a memory, and 念念 generates a living world you can explore — slowly, gently, at your own pace. No controllers. No time pressure. Just your finger, your voice, and a world that knows you.

---

## 2. Three Modes of World Generation

### Mode A: Photo → World
```
[Grandma takes photo of old family album]
              ↓
[念念's world model: generates 3D scene from 2D image]
              ↓
[Interactive world: her childhood street, her wedding venue,
 the park where she walked her first dog]
              ↓
[Explore: walk down memory lane, literally]
```

- Take a photo of anything — a physical photo, a painting, a view from the window
- 念念's world model extrapolates the scene into a 3D explorable environment
- The world is "filled in" with era-appropriate details (1960s cars, that specific tree that used to be there)
- AI fills gaps with culturally and temporally appropriate content

### Mode B: Pre-Built Worlds
```
[Curated library of serene, slow-paced worlds]
        ↓
┌───────────────┼───────────────┬───────────────┐
↓               ↓               ↓               ↓
Japanese        Parisian        English         Grandma's
Zen Garden      Café, 1950s     Countryside     Hometown
```

- Professionally designed, AI-populated worlds
- Themes: nature (gardens, forests, beaches), nostalgia (period-accurate streets), calm (rainy coffee shop, library by the fire)
- New worlds generated weekly based on user preferences
- Multi-user: family members can visit grandma's world together

### Mode C: Image → Gentle Game
```
[Photo of a koi pond]
        ↓
[念念: generates a simple interactive scene]
        ↓
[Tap to feed the koi → they swim toward your finger
 Koi remember you → they grow over weeks
 New fish appear seasonally]
```

- Genie-style: single image → simple, slow game
- Designed for elderly: no reflexes, no failure states, no time limits
- Persistent: the garden grows. The birds remember the songs you like.
- Micro-interactions: tap to water plants, swipe to change seasons, speak to call animals

---

## 3. Design Principles for Elderly Interaction

| Principle | Implementation |
|-----------|---------------|
| **No time pressure** | No timers. No fail states. No "game over." |
| **Familiar, not sci-fi** | Scenes default to natural, warm, nostalgic settings. No neon, no abstract geometry. |
| **Large touch targets** | Minimum 72pt tap zones. Swipe sensitivity tuned for arthritic fingers. |
| **Voice-first option** | "Go to the garden." "Show me the birds." Full hands-free mode. |
| **Incremental complexity** | Start with 2 interactions (look + tap). Gradually introduce swipe, pinch, voice. |
| **Memory triggers** | AI injects personalized details: "This looks like the oak tree from your wedding photo." |
| **Low cognitive load** | One world at a time. Clear exits. No multitasking. |
| **Offline-capable** | Core worlds run on-device. No internet required for daily use. |

---

## 4. Technical Architecture

念念 uses a **hybrid architecture**: World Labs' Marble API for world generation,
plus local procedural fallback and memory layer.

```
┌─────────────────────────────────────────────────────────┐
│                   MOBILE DEVICE (Edge)                    │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Local Fall-  │  │ Renderer     │  │ Memory Layer │  │
│  │ back Worlds  │  │ (WebGPU/     │  │ (personalized │  │
│  │ (procedural) │  │  Metal)      │  │  worlds)      │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         └─────────────────┼─────────────────┘            │
│                    ┌──────┴──────┐                       │
│                    │ Interaction │                       │
│                    │  (Touch,    │                       │
│                    │   Voice)    │                       │
│                    └─────────────┘                       │
└──────────────────────────┬──────────────────────────────┘
                           │
                     Image Upload
                           │
┌──────────────────────────┼──────────────────────────────┐
│                    MARBLE API (World Labs)                 │
│                                                           │
│  1. POST /media-assets:prepareUpload  ← get signed URL   │
│  2. PUT  image to signed URL          ← upload photo     │
│  3. POST /worlds:generate             ← text + image     │
│  4. GET  /operations/{id}             ← poll progress    │
│  5. GET  /worlds/{id}                 ← get 3D world     │
│                                                           │
│  Model: marble-1.1 / marble-1.1-plus                     │
│  Pricing: 1,500 credits/world (~$1.20 USD)               │
│  Latency: 30-120 seconds                                 │
└─────────────────────────────────────────────────────────┘
```

### Generation Pipeline (Photo → World)

```
[User takes photo] → [Upload to Marble] → [Submit generation]
                                               ↓
[Poll every 3s] ← [Operation: processing] → [Progress: 0→100%]
       ↓                                            ↓
[Timeout? 5min]                              [Completed]
       ↓                                            ↓
[Fallback: procedural world]              [Retrieve world data]
                                                    ↓
                                          [Embed in 念念 renderer]
```

### Marble API Integration (`src/loom/marble_api.py`)

| Component | Description |
|-----------|-------------|
| `MarbleClient` | Full REST client: upload, generate, poll, retrieve |
| `MockMarbleClient` | Fallback when no API key — simulates the flow for dev |
| `generate_world_from_photo()` | One-shot convenience function |
| `get_client()` | Auto-detect API key, return real or mock client |

### Local Fallback (procedural)
- When no API key is configured, 念念 falls back to procedural tile-based worlds
- 12 pre-built scenes + 4 gentle games always available offline
- Photo→World mode with mock client: simulates the 4-step pipeline for demos

### Interaction Stack
- **Rendering**: WebGPU (browser) or Metal (native iOS). Low-poly with warm lighting — stylized, not photorealistic. Photorealism ages poorly on mobile + can be uncanny for elderly.
- **Touch**: Custom gesture recognizer tuned for elderly motor patterns (slower swipes, longer holds, larger tap areas)
- **Voice**: On-device ASR (Whisper.cpp tiny) for command recognition. "Go home." "Show garden." "Call the bird."

---

## 5. The Memory Layer: Worlds That Remember You

This is 念念's moat. Every world is personalized.

```
User visits the Garden world for the 12th time.
  → The cherry tree they tapped last week is now in full bloom.
  → The robin they named "Chirpy" lands on their shoulder.
  → Today is their late wife's birthday — the sky turns her favorite color.
  → AI whisper: "The garden remembers her, too."

User takes a photo of their old kitchen.
  → Generated world includes: the specific tile pattern, the window facing east,
    the sound of the kettle that always whistled at 4pm.
  → User's daughter (remote) visits the same world. She sees her childhood kitchen.
  → Both explore together, voice-connected.
```

### Memory Data Model
```
User.memories = [
  {type: "place", name: "Childhood Home", era: "1960s", details: [...]},
  {type: "person", name: "Li Wei (wife)", relationship: "spouse", important_dates: [...]},
  {type: "routine", name: "Morning Garden", time: "07:30", action: "water plants"},
  {type: "preference", name: "BirdSounds", species: ["robin", "sparrow", "nightingale"]},
]
```

The world model reads these memories and weaves them into the generated environment. The world becomes a living memorial — not a sad one, but a warm, ongoing one.

---

## 6. Target Market

### Demographics
- **Primary**: 65-85 years old, mild cognitive decline or social isolation
- **Secondary**: 55-65, tech-curious, exploring retirement
- **Purchaser**: Often adult children (40-55), buying for parents

### Market Size (China)
- 65+ population: 220 million (2025)
- Smartphone penetration among 65+: 55% and growing fast
- "Silver economy" market: ¥7 trillion (2025), projected ¥30T by 2035
- Loneliness rate among elderly living alone: 40%+

### Business Model
1. **Freemium**: 3 free worlds/month, unlimited pre-built worlds
2. **Family Plan**: ¥68/month — unlimited worlds, multi-user, family sync
3. **Memory Pro**: ¥128/month — AI memory curator, weekly new worlds, priority generation
4. **B2B**: Senior living facilities — site license with custom worlds (their gardens, their common rooms)

---

## 7. MVP Scope (This Repository)

### a) Concept Design & Product Plan
→ This document (PLAN.md) + bilingual READMEs

### b) World Engine Prototype
```
src/loom/
├── __init__.py
├── marble_api.py      # World Labs Marble API client (photo → 3D world)
├── world_engine.py    # Procedural world generation (fallback)
├── scenes.py          # Pre-built scene library
├── interaction.py     # Touch/voice interaction models
├── memory_layer.py    # Personalization & world state persistence
```

### c) Interactive Prototype (Streamlit)
```
app/
└── streamlit_app.py   # Three-mode demo:
                        - Photo → World (simulated generation)
                        - Explore pre-built worlds (canvas-based)
                        - Gentle games (tap-to-interact scenes)
```

- Procedural tile-based world generation (forests, gardens, streets)
- Canvas-rendered explorable worlds
- Touch interaction simulation
- Memory layer demo (world remembers previous visits)

---

## 8. Technical Feasibility (2026)

### What Exists Now
- **World Models**: Google Genie 2 (2024, unreleased), Gen (DeepMind, 2025), Oasis (Decart, 2024, Minecraft in real-time), GameNGen (Google, 2024, Doom diffusion)
- **On-device inference**: llama.cpp, MLX, Core ML — 1-3B models run at 15-30fps on iPhone 15 Pro
- **3D Gaussian Splatting**: Single-image-to-3D (Luma AI, 2024). Run on-device via Metal.
- **Whisper.cpp**: On-device speech recognition, <50MB, real-time

### What Needs to Be Built
- **Elderly-specific world model**: Fine-tuned on warm, natural, period-accurate scenes
- **Interaction framework**: Touch models tuned for elderly motor patterns
- **Memory-weaving engine**: LLM + world model integration for personalized worlds
- **Multi-user sync**: Low-bandwidth world state sync for family visits

### Timeline to Feasibility
- **12 months**: End-to-end Photo→World pipeline (single scene, 30s generation)
- **18 months**: Memory layer + personalization
- **24 months**: Multi-user + family features
- **36 months**: Full consumer launch

---

## 9. Competitive Landscape

| | 念念 | VR (Meta Quest) | Tablet Games | Photo Apps |
|---|---|---|---|---|
| **Barrier** | Zero (phone) | High (headset) | Medium | Zero |
| **Interaction** | Touch + Voice | Controllers | Touch | Touch |
| **Pace** | Slow, gentle | Fast, intense | Mixed | Passive |
| **Personalization** | Deep memory | None | None | None |
| **Multi-user** | Family visits | Some | Rare | Share only |
| **Cognitive benefit** | Active recall | Spatial only | Puzzle only | None |
| **Elderly-designed** | ✅ Core DNA | ❌ | ❌ | ❌ |

---

## 10. Risks & Mitigations

| Risk | Severity | Mitigation |
|------|----------|------------|
| World model quality insufficient | High | Start with pre-built worlds. Photo→World is aspirational v2. |
| Elderly smartphone competency | Medium | Voice-first mode. Family setup. Ultra-simplified UI. |
| Uncanny valley in generated worlds | Medium | Stylized low-poly aesthetic. Never photorealistic. |
| Privacy (personal memories on cloud) | High | Everything on-device. Cloud only for generation. |
| Regulatory (senior tech in China) | Medium | Comply with elderly protection laws. Partner with senior orgs. |

---

## 11. Why Now?

1. **World models are real**: Genie, Gen, Oasis — 2024-2025 proved diffusion-based world models work. In 18 months they'll be mobile-ready.
2. **Aging tsunami**: China's 65+ population grows by 5M/year. Japan, Korea, Europe simultaneously.
3. **Loneliness is quantifiably deadly**: WHO equates chronic loneliness to smoking 15 cigarettes/day. A world that remembers you is therapeutic.
4. **No elderly-native AI product exists**: ChatGPT is text-heavy. Midjourney is prompt-heavy. VR is headset-heavy. The gap is massive.
5. **Family guilt is a powerful acquisition channel**: Adult children feel guilty about not visiting. 念念 gives them something they can actually do.

---

## 12. Inspirations

- **Google Genie** — proved image→interactive world is possible
- **Oasis (Decart)** — proved real-time diffusion worlds on consumer hardware
- **Animal Crossing** — proved gentle, slow-paced worlds have mass appeal
- **Pokémon GO** — proved phone-as-portal works for all ages
- **Minecraft** — proved procedural worlds + creativity = infinite engagement
- **The Japanese concept of "ikigai"** — a reason to wake up. A world waiting for you is ikigai.
