# Third-party notices

This package is licensed under the Apache License 2.0 (see `LICENSE`). Some skills under `skills/deps/` are copied or
adapted from the open-source projects below. Those files remain under their original MIT licenses, reproduced in full
here. Where a copy was changed, the change is a `## Kiro Crew notes` section added at the end of `SKILL.md`, or a small
wording edit; the per-skill list is in each entry.

The same license texts are in `LICENSES/`. `python3 tools/check_upstream.py` compares each copy with its
upstream at the pinned commit (it needs network access to raw.githubusercontent.com).

## pstack (cursor/plugins)

- Repository: https://github.com/cursor/plugins (folder `pstack/`)
- Commit: `2776ddd2355d6d6c8747d3964600f28daf62f049` (no-comments from `bb68f2365eceafa0cb2d253112f675acf5f144cc`; the file is the same at both)
- License: MIT, from `pstack/LICENSE`
- Skills:
  - Copied unchanged: blast-radius, correct, figure-it-out, how, in-your-own-words, interrogate, ketchup,
    principle-sequence-verifiable-units, principle-type-system-discipline, tdd, typescript-best-practices, unslop
  - Copied with one-word edits: show-me-your-work (`scripts/log.sh` comment), why (`references/sources/databricks.md`)
  - Adapted (Kiro Crew notes added): create-formal-verification-skill, statechart (also one-word edit; `scripts/test/` left out),
    no-comments (description and steps 1, 3 and 4 rewritten; `COMMENT-SICKO.md` is `pstack/agents/comment-sicko.md`, unchanged)

```
MIT License

Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## mattpocock/skills

- Repository: https://github.com/mattpocock/skills
- Commit: `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`
- License: MIT, from `LICENSE`
- Skills:
  - Adapted (Kiro Crew notes added, body unchanged): diagnosing-bugs, grilling, research
  - Adapted (Kiro Crew notes added, plus edits): codebase-design (two one-word edits), to-questionnaire (description;
    `disable-model-invocation` removed), writing-for-agents (description)

```
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
