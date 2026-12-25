---
name: glb-container-integrity
description: Triage malformed GLB transport before interpreting missing textures or geometry.
---
# Container integrity decision GLB-C01
For a binary glTF 2.0 delivery, verify the 12-byte header (magic glTF, version 2, declared total length), then walk each 8-byte chunk header and validate lengths and 4-byte alignment. The JSON chunk must be first and parse as an object; do not guess missing bytes. A valid header alone is not a valid GLB. Report a transport blocker for truncated, overlong or malformed chunks. Re-export or re-transfer the unchanged source before investigating material behavior.
This preflight is not a complete glTF validator; use the Khronos validator for conformance and a matching-camera render for appearance. No repair should silently rewrite delivery content.
Primary reference: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#glb-file-format-specification
