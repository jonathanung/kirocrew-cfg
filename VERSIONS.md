# VERSIONS

Package version 1.0.0. Every bot bundle starts at 1.0.0 (`version` in its kirobot.json).

Snapshot taken 2026-12-01T05:38:26Z by `tools/snapshot.py`. The originals were read, never edited.
Refresh: `python3 tools/snapshot.py`. Drift check: `python3 tools/snapshot.py --check`.
Live edits come back with `python3 tools/skills.py pull`, which re-runs this.

## Review skills (`skills/warden/`)

| Skill | Source | version | SKILL.md mtime (UTC) | SKILL.md sha256 | Files |
|---|---|---|---|---|---|
| warden | `~/.kiro/crew/skills/warden` | - | 2026-11-26T21:54:40Z | `e479742a6a8ed1c4c0e9d76ed41d38cdee52bc14d3aa1acb6e77b90a71df08a1` | 2 |
| warden-core | `~/.kiro/crew/skills/warden-core` | - | 2026-11-26T21:54:40Z | `3a5008ce9b76504f1ec9fbc71cbc020e28d7d9ac09d6e30994c6c52350f14548` | 1 |
| warden-dev | `~/.kiro/crew/skills/warden-dev` | - | 2026-11-26T21:54:40Z | `06d23dc990f6a193122c6f89c633351b2bbf4c23d906ab2b3dc3b6ccbccb036e` | 1 |
| warden-evals | `~/.kiro/crew/skills/warden-evals` | - | 2026-11-26T21:54:40Z | `03fcc2d75be3c29ed714abca7dd49818c850ab3a34cbc7784c8f26f19fbbab24` | 2 |
| warden-orchestrator | `~/.kiro/crew/skills/warden-orchestrator` | - | 2026-11-26T21:54:40Z | `89994bbd7c9e099f4937b05765f5a82a52f022fbad8e1454236866e653dcafa8` | 1 |
| warden-formal-verification | `~/.kiro/crew/skills/warden-formal-verification` | 1.0.0 | 2026-11-26T21:54:40Z | `214af3b99433b14598e4b59e78aea6983ad66dbb0a3b5cdbc89eee813f555078` | 1 |
| create-warden | `~/.kiro/crew/skills/create-warden` | - | 2026-11-26T21:54:40Z | `9aa0ac01d81d7e1bfd9c0b89854b283c6761a1e63a2327f69c26b62d41a8eede` | 1 |
| for-warden | `~/.kiro/crew/skills/for-warden` | 1.11.0 | 2026-11-26T21:54:40Z | `e10461c78706517b4819af145cb5906b2a5b608d796e1938135faf77fabd7469` | 2 |

## Project-specific skills (`skills/project/`)

| Skill | Source | version | SKILL.md mtime (UTC) | SKILL.md sha256 | Files |
|---|---|---|---|---|---|
| warden-example | `~/.kiro/crew/skills/warden-example` | - | 2026-11-26T21:54:40Z | `686e11b7b23aaf073a616bbd1a59d34424caa910f7e83b000f57f03b1d2c5bca` | 1 |

## Dependencies (`skills/deps/`)

| Skill | Source | version | SKILL.md mtime (UTC) | SKILL.md sha256 | Files |
|---|---|---|---|---|---|
| blast-radius | `~/.kiro/crew/skills/blast-radius` | - | 2026-11-26T21:54:40Z | `2e10745b97f5862323dcda3b29ca60d56b5c3c98e37020085d26b48efbe0a436` | 1 |
| correct | `~/.kiro/crew/skills/correct` | - | 2026-11-26T21:54:40Z | `e347045d00c967a0b831ef883cc6ac79d21329aa10b5968637df95de7febf0ba` | 1 |
| interrogate | `~/.kiro/crew/skills/interrogate` | - | 2026-11-26T21:54:40Z | `3f3c2e9b8cf6b180dba9f32a4aff85e5691b09805232468e37a0ba45437a9984` | 1 |
| no-comments | `~/.kiro/crew/skills/no-comments` | - | 2026-11-26T21:54:40Z | `9e85ed37c0dab3ed3037058951842946a016f00d898f04382379b6ac4ddb2b5a` | 2 |
| unslop | `~/.kiro/crew/skills/unslop` | - | 2026-11-26T21:54:40Z | `ccab208e315ce05e2fab8eeee2f7879f1289b5c6844840b2d307adf31c79144f` | 1 |
| why | `~/.kiro/crew/skills/why` | - | 2026-11-26T21:54:40Z | `144d42e7712723d763e607bc0a969e5f1cdf83ec7228519d87677cc534571bed` | 13 |
| writing-for-agents | `~/.kiro/crew/skills/writing-for-agents` | - | 2026-11-26T21:54:40Z | `5c52ecc8e596b10306d374cf6f9770a4252b00340139ed8df587c6fff1d67605` | 2 |
| codebase-design | `~/.kiro/crew/skills/codebase-design` | - | 2026-11-26T21:54:40Z | `4bc522c6c33833660eac7be6719406b8176ea6f1a156617078baf1e478bc30d8` | 3 |
| create-formal-verification-skill | `~/.kiro/crew/skills/create-formal-verification-skill` | - | 2026-11-26T21:54:40Z | `3fa8546ccd4673eb62bee12388ff86d2c69cbba20733d9047fd05fd67d8e6d3d` | 1 |
| diagnosing-bugs | `~/.kiro/crew/skills/diagnosing-bugs` | - | 2026-11-26T21:54:40Z | `9a2477bda27a7c0234a068ede74d6a425f6d951c0588ff2f9196462a44c4f91b` | 2 |
| how | `~/.kiro/crew/skills/how` | - | 2026-11-26T21:54:40Z | `08a00079bb15b4258874ac3ff62d4ca7e94350ffedb521d0fd296dc9dd21904e` | 3 |
| principle-sequence-verifiable-units | `~/.kiro/crew/skills/principle-sequence-verifiable-units` | - | 2026-11-26T21:54:40Z | `2ccbbacc56ace5afdfb8670cef19d7bd009fb2a0033b9a741cbdf2b6baf72187` | 1 |
| principle-type-system-discipline | `~/.kiro/crew/skills/principle-type-system-discipline` | - | 2026-11-26T21:54:40Z | `5cdaf79785e3c12b2592b9469ee8c272143eb86ab7a18d8382197cea5fd30106` | 1 |
| research | `~/.kiro/crew/skills/research` | - | 2026-11-26T21:54:40Z | `653127a29976035cabb2614b0a46ebd02aafb83c7af0249b8c26e726845cb9ff` | 1 |
| statechart | `~/.kiro/crew/skills/statechart` | - | 2026-11-26T21:54:40Z | `11e834b65fdca910fa2232cfc27ae8d321257bff34d87a82557dcf74e54367df` | 31 |
| tdd | `~/.kiro/crew/skills/tdd` | - | 2026-11-26T21:54:40Z | `eeb868e2dfebee528d730a67d7b17498fac4bb85dec2e38bc5c5176aca4d5d2f` | 1 |
| typescript-best-practices | `~/.kiro/crew/skills/typescript-best-practices` | - | 2026-11-26T21:54:40Z | `ec1dac086d3708e5940d45d250c30a37dd953b4e3cb2ca0692f5851d7a039e27` | 2 |
| figure-it-out | `~/.kiro/crew/skills/figure-it-out` | - | 2026-11-26T21:54:40Z | `bdb23cdbd82a1e6af094b495691c832a6f7f3ab9706ba9edbeb664ef51a726e1` | 1 |
| grilling | `~/.kiro/crew/skills/grilling` | - | 2026-11-26T21:54:40Z | `a57a8dd1f0e742e023e6cd6abbdc08266ce7c6aec597deb347209365521f382c` | 1 |
| in-your-own-words | `~/.kiro/crew/skills/in-your-own-words` | - | 2026-11-26T21:54:40Z | `fa8ba74e27d7be371dc270ec78bbf816411477d0dfab185356c861ac8dd413ad` | 1 |
| ketchup | `~/.kiro/crew/skills/ketchup` | - | 2026-11-26T21:54:40Z | `f2923ffd14f6fc778f75a47aaed1f317fb5fd00b5701ca769d6446c74106dead` | 1 |
| reply-like-me | `~/.kiro/crew/skills/reply-like-me` | - | 2026-11-26T21:54:40Z | `455e7322fa6751a5b6e8a1fec2c9f180bb876202db17cab590283c4cb606fa1d` | 1 |
| show-me-your-work | `~/.kiro/crew/skills/show-me-your-work` | - | 2026-11-26T21:54:40Z | `920a8217cbb62f92a2222fb81fc9eab17ecd554a0277e444a95a927195139bd1` | 3 |
| to-questionnaire | `~/.kiro/crew/skills/to-questionnaire` | - | 2026-11-26T21:54:40Z | `359d4510080dbc6122f6b36d858f69c4a59b59eb76802fee9db2d3f10b8e5817` | 1 |
| code-reviews | `~/.kiro/crew/skills/code-reviews` | 1.0.0 | 2026-11-26T21:54:40Z | `a306fd67988570d5745d20e370f62df02a61c5accbf4f9a43b01c6da276b34b2` | 5 |

## Path replacements in the copies

None. No copied file held an absolute home path, so every copy is byte-for-byte its source.
