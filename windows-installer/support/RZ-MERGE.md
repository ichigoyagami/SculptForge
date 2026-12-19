# SculptForge 0.14.4 RZ 1

This build starts from the complete 0.14.4 source. RZ additions are opt-in under **RZ Features** in either interface layout. The regular Brush, Mesh, View, Render and Transform menus keep the upstream tools.

## What was merged

This update retains the complete 0.14.4 changes: multi-image scene references, booleans, circle selections, Python scripting, modifier brushes, My Panel, viewport shadows and AO, higher resolution remeshing, and the upstream brush, history and Windows save fixes.

Native references are under View > Reference images. The legacy RZ reference remains separate so existing RZ projects retain their embedded image, placement and mesh-opacity settings. The two reference systems use separate actions, types and renderer programs.

Replay also records the Shift/Ctrl brush assignments and intensities so a later change to a modifier brush does not change the recorded stroke.

- All upstream 0.14.4 features, including Cloth and Drape, garment patterns, Tube tools, edge creases, linked Parts and folders, Stencil projection, brush packs, Figure Pose, deformation stacks and the performance fixes.
- Upstream lighting controls replace the custom lighting panel. Upstream branching Sculpt Timeline is the single history. The old RZ history strip and overlapping Gizmo deformer engine are removed.
- Mirror, Extraction and Visibility stay separate sections and use the upstream implementations. **Delete Hidden** is in Mesh > Parts & Geometry > Visibility, and RZ Features > Visibility / Delete Hidden.
- Reference Image keeps its own image, opacity, mesh opacity and placement, saved inside the project. It is independent from **Spotlight / Stencil**, the upstream image projection tool. This is not a claim of ZBrush Spotlight parity.
- DynaMesh remains accessible by name, using the native background voxel remesher and its cancellation and texture preservation. Surface nets produce quads. Keep Masked retains original polygons and may introduce transition triangles.
- The view cube shows the actual camera rotation. Face text turns with the view, the header reports roll and upside-down views, face buttons snap to upright views, and Upright removes roll without changing the viewing direction.

New Quad Sphere is available in RZ Features > DynaMesh for an all-quad starting mesh. The native sphere remains available separately.

## 0.14.4 additions

Polygon modelling, Split view, Scatter, Solidify, editable primitives, Creature Skin brushes, curve editing, cloth wind, multiple lights, HDRI import, custom shelves and My Panel controls are retained from upstream. The new orientation ball remains available beside the RZ roll-aware view cube. Upstream brush, intensity, masking, remesh and dense-mesh fixes are integrated with the retained RZ kernels. Official one-click updates remain disabled to preserve this branch.

## Both brush sets

The main brush picker (B), Brush palette and Library Brush tab include RZClay, RZClayBuildUp, RZSmooth and RZDamStandard beside the upstream brushes. Their stable actions also work on shelves and in command search. Regular named upstream brushes use upstream behaviour. RZ Features > Modified Brushes selects RZ Clay, RZ Clay Buildup, RZ Smooth or RZ Dam Standard. **Use Upstream Behaviour** switches back. Size, intensity, falloff and alpha settings have separate stored identities for each set.

RZ Clay uses a stroke-stable plane and a bounded displacement. RZ Clay Buildup has the retained square footprint and follows the stroke direction. RZ Dam Standard carves a transverse groove with adjustable side pinch. RZ Smooth adapts its passes to mesh density and has Standard, Stronger and Volume modes. RZ kernels respect masks, visibility, symmetry, backface masking and Stencil. Micro-displacement levels continue to use upstream micro kernels. Predictive ghosts are disabled for RZ brushes because those shaders implement upstream kernels; background computation is retained.

**1** repeats the recorded last stroke, including the original brush, subtraction, pressure, mask or smooth modifier, symmetry and image projection. It restores the brush selected before replay. A successful geometry action can be repeated too. This session-only replay is separate from the single upstream undo history.

RZ Knife, Clip and Slice profiles are explicit alternatives to native Cut. Use Ctrl+Shift with the selected Line, Polyline or Rectangle. Knife supports open convex profiles and requires visible, unmasked geometry. Clip moves vertices without removing topology and respects masks. Slice retains both sides as face groups and follows the retained Slice convention without standard symmetry. Topology tools require baked Micro and no subdivision levels. Native Cut supports its own added modes and cap fixes.

## Installation and source

The Windows installer updates the SculptForge installation in place. Keep project files in your own folders. The matching source archive includes installer recipes and build notes.

This custom build does not use the official one-click updater, which would install the official build and replace the RZ additions. Install a newer RZ installer to update this branch. Upstream signing and download validation code is retained.

The Windows cross-build includes WebRTC. Sandboxed WebAssembly plugins are unavailable in this MinGW build because upstream provides its Windows runtime for MSVC. The source retains plugin support for supported compilers.

## Validation

The source includes focused core tests and UI fixtures for the merge, replay and reference images. Distributed binaries include validation details in support/TEST-REPORT.txt. Run the supplied Test Installation shortcut to check the Windows installation locally.
