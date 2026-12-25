# Offline GLB triage: cite before you repair

**Knolo Open-Source Challenge | Lane 3 | Apache-2.0**

3D production agents often receive a mesh that imports gray, loses material references, or looks broken. Merely asking an AI to “fix all UVs” risks destructive changes. This pack teaches a narrow triage sequence and attaches a verifiable Knolo rule to each synthetic decision: transport integrity first, texture dependency second, UV binding third. It never manually rewrites an asset or sends files to a hosted service.

## Quick start

Required: Node.js 22+ (tested Node 24), Python 3, npm. Install pinned free dependencies locally:
```sh
npm ci --ignore-scripts --no-audit --no-fund
python -m unittest -v
python preflight.py demo
python replay.py new-receipts
```

The last command mounts the exported V5 image using the actual read-only stdio MCP server, searches each decision's three original field notes, exports a redacted receipt and independently verifies and cites it. It mutates a temporary copy of the image to show verification fails when bytes are altered. No network or model calls occur during replay. Use a fresh target directory for each replay.

| Synthetic problem | Triage | Rule |
|---|---|---|
| Truncated GLB bytes | Re-export/re-transfer | GLB-C01 |
| External texture URI | Confirm bundle dependency; no URL fetch | GLB-T02 |
| Missing selected UV accessor | Check material binding; don't rewrite UVs blindly | GLB-U03 |
| Metadata reference pass | Continue with a real validator and matched-camera render | No finding |

The synthetic fixtures are deliberately metadata-only; they are not renderable assets. The script is a narrow structural preflight, not glTF conformance, a renderer, a full security scanner, or proof of correct texture assignment. In particular it does not check all accessors, binary geometry, actual image payloads, or unsupported extension behavior. A receipt proves integrity of the retrieved rule and authorization, not how an asset looks or whether a claim is true. For actual conformance use the official [Khronos glTF Validator](https://github.khronos.org/glTF-Validator/).

## Verified artifact

- V5 SHA-256: `6167bff65875da5b912b99a80e30e94e353f93692d7dfc35c132db4683fd3075`
- State root: `sha256-442e488918b6653ca2832f8726908e96c167b14c3c4ec10f2bbf986392bd3337`
- Source: original field notes under skills/
- Evidence: evidence/skills.v5, policy.json, triage-demo.json, test-output.txt, replay-output.txt, and three redacted bundles with verify and cite outputs.
- Upstream challenge versions: @knolo/cli 6.2.11, @knolo/box 0.1.2, @knolo/mcp 0.2.4.

Verify a shipped example without replay:
```sh
node_modules/.bin/knolo receipt verify evidence/receipts/missing-uv-set.receipt.json --pack evidence/skills.v5
node_modules/.bin/knolo receipt cite evidence/receipts/missing-uv-set.receipt.json --pack evidence/skills.v5
```

Primary reference: [Khronos glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html). The original notes paraphrase relevant concepts; no existing assets, third-party code, account data, private transcripts or credentials are included. Challenge docs provide the pack and receipt workflow.

AI disclosure: Authored and tested by an AI assistant using synthetic data. Licensed under Apache-2.0 with the human entrant’s explicit approval. The entrant is GitHub user 384681247. No claim is made about awards or eligibility.
