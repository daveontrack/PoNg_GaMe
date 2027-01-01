# Computer Graphics Project Report — Pong Game

## 1. Project Introduction
This project is a Python OpenGL/GLUT Pong arcade game extended with computer graphics demonstrations based on the supplied lecture documents.

## 2. Project Objectives
- Preserve the existing Pong game.
- Demonstrate viewing pipeline, projections, transformations, clipping, and 3D graphics concepts.
- Provide interactive controls and a written requirements mapping.

## 3. Technologies and Libraries
- Python
- PyOpenGL / GLUT
- Pygame (mixer)
- SQLite
- Flask (dashboard)

## 4. Requirements Mapping (Lecture Topic -> Implementation)

### Chapter 4: Viewing Pipeline and Projections
| Lecture Topic | Implementation | File |
|---|---|---|
| Modelling transformation (translate/rotate/scale) | Demo: Transformations mode | graphics_demo.py |
| Viewing transformation (camera) | Demo: Viewing Pipeline mode | graphics_demo.py |
| Window-to-viewport | Demo: Window-to-Viewport mode | graphics_demo.py |
| Clipping (point/line, Cohen-Sutherland) | Demo: Clipping Algorithms mode | graphics_demo.py |
| Parallel/orthographic/oblique/perspective projection | Demo: Projection mode | graphics_demo.py |
| OpenGL viewing pipeline (modelview/projection/viewport) | Demo: Viewing Pipeline mode | graphics_demo.py |

### Chapters 5 and 6: 3D Graphics and Surface Rendering
| Lecture Topic | Implementation | File |
|---|---|---|
| 3D objects (cube, tetrahedron, octahedron, dodecahedron, icosahedron) | Demo: 3D Objects mode | graphics_demo.py |
| Wireframe/solid rendering | Demo: Wireframe and Solid mode | graphics_demo.py |
| Boundary reps / polygonal meshes / space partitioning | Demo: 3D Objects mode (explanation) | graphics_demo.py |
| Quadric/cubic surfaces (sphere, cylinder) | Demo: 3D Objects mode | graphics_demo.py |
| Light sources (point/directional/spotlight) | Demo: Lighting mode | graphics_demo.py |
| Lighting and attenuation (ambient/diffuse/specular, radial/angular) | Demo: Lighting mode | graphics_demo.py |
| Animation and double buffering | Demo: Animation mode + game loop | pong1.py / graphics_demo.py |

## 5. Implementation Plan (Stages)
1. Add "Computer Graphics Demonstrations" menu option and CG menu.
2. Implement transformations demo.
3. Implement viewing pipeline and window-to-viewport demos.
4. Implement Cohen-Sutherland clipping demo.
5. Implement projection modes demo.
6. Implement 3D objects and rendering styles demo.
7. Implement lighting and attenuation demo.
8. Implement animation and double buffering demo.
9. Add documentation, screenshots, and testing report.

## 6. Original vs New Features
- Original Pong features: gameplay, audio, database, achievements, tournaments, replays, power-ups.
- New CG features: demonstration modes only; no change to gameplay data.

## 7. Testing
- Each demo tested independently.
- Original game tested after integration.

## 8. Conclusion
The CG demonstration module will be added incrementally without breaking existing features.
"