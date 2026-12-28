# Knowledge Base (KB) authoring guide

The KB is the corpus the AI Assistant queries at runtime via `query_knowledge`. BM25 + ONNX embeddings rank entries; the assistant uses the top hits as in-context guidance. **A well-tagged, well-titled entry retrieves; a poorly-tagged one stays invisible.**

## Layout

```
Resources/Knowledge/
  02_task_recipes/      Step-by-step recipes for user-asked outcomes ("import a 3D asset", "create a PBR material").
  03_domain_concepts/   Reference material the recipes link to ("property reference", "shader-reference", "render-pass reference").
  04_project_patterns/  Domain-specific patterns (HMI clusters, FBX naming conventions for cars).
  05_error_corrections/ "When you see X, here's why and what to do." Anti-patterns + recovery procedures.
  06_best_practices/    Curated practice (batch tools, prefab usage, validation playbook).
  _tag_vocabulary.json  Canonical tag list. CI rejects off-vocabulary tags (KAA-41).
  corpus_embeddings.bin / corpus_embeddings_index.json
                        Precomputed ONNX vectors. Regenerate when KB content changes:
                          dotnet run --project tools/ComputeCorpusEmbeddings -c Release
```

Pick the category that matches the user's intent — "how do I X" → `02_task_recipes`, "what is X" → `03_domain_concepts`, "I got error X" → `05_error_corrections`. Don't cross-post; pick one and link from the others.

## Front matter

Every entry starts with YAML front matter. Required + commonly-used fields:

```yaml
---
title: Short title sentence-cased — verb-phrased for recipes, noun-phrased for references.
description: One- or two-sentence description with the user-search-term keywords. BM25 weights this 2× and ONNX embeds it; specific terms matter.
tags: [tag1, tag2]
source: [docs, plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [token1, token2]
---
```

Field reference:

- `title` — required, non-empty. Drives ranking (3× boost in BM25) and is the gate for "is this an entry?".
- `description` — short, one or two sentences. BM25 weights it 2×; ONNX embeds it.
- `tags` — see [`_tag_vocabulary.json`](_tag_vocabulary.json); CI rejects off-vocabulary tags. Inline array form only — don't put `#` comments inline after the `]` or the parser will read the whole right-hand side as a single string instead of an array.
- `source` — provenance for KB freshness checks (`docs`, `plugin`, `curated`, `api`).
- `kanzi_version` — last verified-against Kanzi version. Bump when you re-verify.
- `ignore_refs` — optional. Per-entry allow-list for backtick-wrapped tokens that aren't tool / property names (JSON literals, made-up example identifiers). Same no-inline-comments rule as `tags`.

## Tags — the rules

1. **Every tag must be a canonical entry in [`_tag_vocabulary.json`](_tag_vocabulary.json)**. CI (`KnowledgeRefCheck`) emits `TR0003` for *every* tag-or-front-matter problem: off-vocabulary tags, aliases used in place of their canonical, duplicate `title:` / `tags:` keys (the runtime YAML parser is last-key-wins so earlier values silently become dead text), and malformed inline arrays (e.g. an inline `# comment` after the closing `]` makes the YAML parser read the whole right-hand side as a single string). Aliases in the vocabulary are *not* acceptable on entries — they exist purely as a drift detector that tells you which canonical to use (e.g. writing `bindings` yields `error TR0003: tag 'bindings' is an alias — use canonical 'binding'`).
2. **If a tag isn't in the vocabulary yet, add it in the same PR.** Open `_tag_vocabulary.json`, insert `{ "tag": "...", "aliases": [] }` alphabetically, and mention the addition (with a short justification) in the PR description. If the new tag has obvious drift potential — plurals, abbreviations, verb-form variants — list those in `aliases` preemptively so CI catches future drift.
3. **Pick tags a user would search for.** Tags weigh 2× in BM25 ranking, so they're a primary retrieval signal. A tag like `recipe` is fine but generic; a tag like `fresnel` or `subsurface-scattering` is what pulls the right entry to the top of a niche query.
4. **No more than ~8-10 tags per entry.** Tag flooding dilutes the signal — each extra generic tag pushes a strong specific tag's weight down.
5. **Prefer concept tags over verbs / tool actions.** "Add", "remove", "list", "set", "verify" rarely retrieve — they're in the entry's body and title anyway. Tag what the entry is *about* (`property`, `discovery`, `validation`), not what it tells you to do.

## After writing a KB entry

1. Build the plugin + run the gold-set tests (`KanziAIAssistantTests`).
2. Run the lint:
   ```
   dotnet run --project tools/KnowledgeRefCheck -c Release -- \
     --tools KanziAIAssistant/Resources/ToolDefinitions.json \
     --kb KanziAIAssistant/Resources/Knowledge \
     --strict-properties
   ```
   Fixes any TR0001 (unknown tool reference) / TR0002 (unknown property reference) / TR0003 (off-vocabulary tag) errors before pushing.
3. Regenerate corpus embeddings:
   ```
   dotnet run --project tools/ComputeCorpusEmbeddings -c Release
   ```
   This rewrites `corpus_embeddings.bin` and `_index.json` so the ONNX retriever sees the new content. CI's `CorpusEmbeddingsConsistencyTests` will fail if the index is out of sync with the .md files.
4. If your entry covers a user query likely to be asked, add a gold-set query for it in `KanziAIAssistantTests/Resources/retriever-gold-set.json` — this guards retrieval quality.

## References

- KAA-40 — `KnowledgeRefCheck` ([tools/KnowledgeRefCheck/](../../../tools/KnowledgeRefCheck/))
- KAA-41 — this guide + `_tag_vocabulary.json` + `TR0003`
- KAA-42 — retrieval-quality floor ([retriever-gold-set.json](../../../KanziAIAssistantTests/Resources/retriever-gold-set.json))
- KAA-44 — gold-set coverage lint for tools ([tools/GoldSetCoverage/](../../../tools/GoldSetCoverage/))
- KAA-51 — runtime-sourced Kanzi property catalog ([tools/KnowledgeRefCheck/kanzi_properties.txt](../../../tools/KnowledgeRefCheck/kanzi_properties.txt))
- KAA-54 — KB freshness check against Kanzi MCP sources
