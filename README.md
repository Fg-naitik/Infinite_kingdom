<div align="center">

# INFINITE KINGDOM

**A cinematic journey through a lost world.**

*Procedural 3D worldbuilding · Surreal architecture · Cinematic animation*

![Blender](https://img.shields.io/badge/Blender-3D%20Environment-E87D0D?style=for-the-badge&logo=blender&logoColor=white)
![Python](https://img.shields.io/badge/Python-bpy-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-Prototype-555555?style=for-the-badge)

</div>

---

## Overview

**Infinite Kingdom** is a procedural 3D environment and cinematic animation project built with Blender and Python. It explores a surreal alpine world where colossal ancient stone rings tower over a lost civilization, turquoise waterways, snow-covered mountains and cascading waterfalls.

The scene is generated programmatically using Blender's Python API, combining custom mesh construction, procedural terrain, shader-based materials, atmospheric lighting and an animated camera. The goal is to capture a sense of mystery, monumental scale and exploration without relying on external 3D assets.

## Project Preview

<!-- Add a genuine Blender screenshot here after uploading preview.png to the repository root.
![Infinite Kingdom — Blender viewport preview](preview.png)
-->

> **Preview status:** A still scene has been rendered locally. A repository preview and the complete cinematic video are not yet available. Full animation rendering remains unverified due to local hardware limitations.

## Key Features

- **Procedural terrain:** Continuous alpine valleys, jagged mountain peaks, snowy elevations and eroded cliffs.
- **Ancient megastructures:** Three monumental stone rings with architectural ribs, masonry, decorative bands and ruined foundations.
- **Lost civilization:** Programmatically generated buildings, terracotta rooftops, bridges and paths.
- **Water systems:** Turquoise lakes, rivers, cascading waterfalls and animated procedural water textures.
- **Environmental details:** Low-poly vegetation, a foreground overlook and a lone explorer for scale.
- **Cinematic camera:** Smoothly interpolated camera positions, orientations and focal lengths throughout the fly-through.
- **Procedural materials:** Node-based rock, snow, grass, water and architectural shaders.
- **Automated setup:** Scene collections, lighting, render configuration and editable Blender project saving.
- **Standalone generation:** The animation script includes the base scene builder and does not require a previous Blender project or external assets.

## Cinematic Fly-through

The camera travels from the explorer's overlook, across the waterfall and ancient city, through the colossal rings, and toward the distant mountain valley.

| Parameter | Default configuration |
| :--- | :--- |
| Duration | 16 seconds |
| Frame rate | 24 FPS |
| Frames | 384 |
| Resolution | 480 × 640 (portrait) |
| Render engine | Eevee preferred; Cycles fallback |
| Video output | MPEG-4 / H.264 when supported |
| Alternative output | PNG image sequence |
| Water animation | Procedural shader motion |

These are the script's configured settings, not a claim that the full video has been successfully rendered.

## Technology Stack

| Technology | Purpose |
| :--- | :--- |
| Blender | 3D scene creation, animation and rendering |
| Python | Procedural modelling and automation |
| Blender Python API (`bpy`) | Meshes, materials, objects, cameras and keyframes |
| `mathutils` | Noise functions, vectors and quaternion rotations |
| Catmull–Rom interpolation | Smooth camera path and focal-length transitions |
| FFmpeg | Video encoding, when available in Blender |

## Repository Structure

```text
Infinite-Kingdom/
├── Infinite_Kingdom_V3_Animation.py   # Standalone scene and animation generator
└── README.md                         # Project documentation
```

Generated Blender projects and rendered media are local outputs, not required repository files.

## Getting Started

### Requirements

- Blender 4.x or a compatible newer version (exact version compatibility is not fully tested)
- A system capable of running Blender
- Sufficient storage and memory for scene generation and rendering

Blender includes its own Python environment. No separate Python installation or third-party Python packages are required for the script.

### Run the project

1. Download or clone this repository.
2. Open Blender and switch to the **Scripting** workspace.
3. In the Text Editor, select **Open** and load `Infinite_Kingdom_V3_Animation.py`.
4. Click **Run Script** (or press `Alt + P` while the Text Editor is active).
5. Switch to **Layout** and enter the active camera view with `Numpad 0` or **View → Cameras → Active Camera**.
6. Press **Spacebar** to preview the camera animation.
7. Select **Render → Render Image** for a still, or **Render → Render Animation** for the complete fly-through.

The script attempts to save an editable `Infinite_Kingdom_Animated.blend` file and configures an `Infinite_Kingdom_Video/` output folder beside the saved project or script, with a home-directory fallback.

### Lightweight preview

On lower-spec systems, use Solid viewport shading and **View → Viewport Render Animation** (or **Render Playblast**, depending on Blender version). Reduce resolution, for example to 360 × 480, and use a shorter frame range for a quick test. Keep the original 24 FPS for normal camera timing, or record viewport playback directly.

## Development Roadmap

- [x] Procedural environment generation
- [x] Ancient ring structures and settlement geometry
- [x] Procedural materials and lighting setup
- [x] Camera path and water animation implementation
- [ ] Upload an authentic Blender viewport or render preview
- [ ] Validate the complete cinematic animation render
- [ ] Optimize scene complexity for lower-spec hardware
- [ ] Improve environmental details, atmospheric effects and final render quality

---

<div align="center">

**INFINITE KINGDOM**

*Beyond the horizon lies a world forgotten by time.*

</div>
