---
name: gltf-texture-dependencies
description: Diagnose a portable asset when images, textures, or external resources are unavailable.
---
# Texture dependency decision GLB-T02
Follow the primitive material to its texture info index, then the texture's core source index to the image. Core image content can live in a bufferView (with MIME type), data URI, or a relative external URI. For offline delivery, do not fetch a remote URL. Flag external dependencies that are not available in the bundle. Confirm indices point to existing entries; an image may exist but bind to the wrong texture, and a valid reference is not proof of intended visual appearance.
Extensions can supply an alternate source; when an extension is required but not supported, report unverified extension handling instead of guessing. A valid core reference is only a structural pass. Compare material slots, source texture identities and same-camera renders before approving appearance.
Primary reference: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#textures
