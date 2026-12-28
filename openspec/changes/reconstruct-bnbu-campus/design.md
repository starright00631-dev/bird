## Context

v89 generates walls mostly by extruding parts in local UTM 49N with relative Z. Its 41-item atlas, six academic links and water references are useful anchors. Many older diagnostics refer to previous geometry. The existing workbench consumes v89-specific evidence and should remain reproducible.

## Goals / Non-Goals

Aim for an exact exterior likeness at pedestrian and aerial scales, including individual buildings, their surroundings and changes in construction. Make known discrepancies visible. Interior floor plans, automatic risk claims, remote uploads and substituting architectural renderings for completed construction are outside this design.

## Decisions

1. Maintain a versioned catalogue of sources and overrides by building and side. Use current OSM geometry with attribution, the existing local frame and original modeled parts. Compare against photographs from the university and architects. A panoramic tour alone limits the viewer to fixed cameras. A scan alone also misses glass, underside detail and named surfaces.
2. Build a reusable scene with spatially grouped detail and shared materials. Use dimensional profiles, actual multi-wing boundaries, occlusion checks between adjacent parts, projecting structures, varied roof and window assemblies and signature landmark geometry. Keep ground, water and paving at explicit elevations. Scale repeated objects by distance or batch them so thousands of details remain usable on smaller devices.
3. Bundle a dedicated Three.js explorer with local assets and a separate v89 workbench in the distribution. Share the existing build tools. Isolating the display revision protects historical mesh IDs and avoids treating generated windows as measured glass. Provide fixed camera presets and local comparison and inspection evidence for each district.
4. Store visit coordinates in metres with model revision, building, observation time, effort, count and a stable visit ID. Preserve the viewing direction for revisits. Validate imports before replacing any data. Export to a local review adapter that requires an explicit reviewed link to a registered pane before producing monitoring rows. Avoid a server dependency in the field.
5. Test the delivered files in Chromium, including phone controls, blocked external traffic and the actual hosted directory layout. Inspect images from walking height and above against other sources. Keep generated data and local caches separate from checked-in inputs.

## Risks / Trade-offs

- Old references and sites under construction can conflict. Track scope and dates per reference, surface discrepancies and retain earlier IDs as aliases.
- Repeated windows imply a level of precision that photos cannot establish. Label inferred geometry, expose independent checks and keep unknowns open.
- Dense scenes can obscure location or perform poorly. Use coherent cameras, adjustable detail, frustum culling and measured frame and startup checks.
- Browser file storage differs by origin. Provide explicit backups, visible persistence feedback and a portable record format.

## Migration Plan

Build the new package alongside the existing one. Validate both before selecting the new entry in the local distribution and hosted build. Roll back by choosing the v89 package. Retain field files independently so rollback never converts or deletes records.
