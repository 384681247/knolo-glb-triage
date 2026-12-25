---
name: gltf-uv-binding
description: Diagnose missing texture coordinate sets and avoid confusing color-space issues with UV indexing.
---
# UV binding decision GLB-U03
Each primitive has an attribute table. A core material texture info selects TEXCOORD_0 by default or TEXCOORD_n when texCoord is n. For every primitive using that material, check the selected attribute exists and points to a valid accessor. KHR_texture_transform may override the coordinate set; honor its texCoord when present. An absent selected attribute is a binding blocker even if a different UV set exists. Do not guess which UV the artist intended.
Normal and other data maps should not be interpreted as sRGB base color. A valid coordinate index cannot prove a visually correct UV layout, tangent orientation, or channel convention. Keep source UVs, inspect a checker and a matched-camera source/target render, then make an explicitly scoped correction.
Primary reference: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#texture-coordinate-sets
