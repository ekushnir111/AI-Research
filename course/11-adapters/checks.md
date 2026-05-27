# Quick checks — Module 11

## 1. Why a *rejection log*? Couldn't the adapter just skip bad entries?

<details>
<summary>Answer</summary>

Silent skips compound. After three runs, you have three sets of dropped entries with no record of *why*. The user can't recover them without re-running the adapter and comparing inputs. The rejection log makes the drops visible and auditable: "27 entries dropped this run; here are the reasons." This is Iron Rule 2 ("No silent skip") from `academic-pipeline/references/literature_corpus_consumers.md`. The rejection log is always written, even when empty — emptiness itself is information.
</details>

## 2. Why is the adapter required to run *out-of-band*?

<details>
<summary>Answer</summary>

So the schema is the only contract between adapter and consumer. If the adapter ran inside the ARS session, every change to the adapter would require an ARS session re-run; conversely, every ARS change might break the adapter. By running out-of-band, the adapter and the consumer are coupled only through the passport file. You can write your adapter in any language (Python, Go, Bash, Excel macros) as long as the output passes `check_literature_corpus_schema.py`.
</details>

## 3. What's the difference between `citation_key` and the BibTeX `@article{key, ...}` key?

<details>
<summary>Answer</summary>

The BibTeX key is the producer's identifier (arbitrary). The `citation_key` in the passport is the consumer's identifier — schema-constrained, lowercase, ending in year. The adapter is responsible for the mapping. Why the schema constraint? So downstream agents can rely on the shape: regex matching, sorting, deduplication all become predictable. If two adapters produced incompatible `citation_key` formats, every consumer would have to handle both. The schema closes that.
</details>

## 4. The adapter never reads PDF content. Why?

<details>
<summary>Answer</summary>

Scope discipline. Reading PDF content opens a Pandora's box: OCR, encoding, layout, encryption, multi-column parsing. The adapter's job is *fast metadata harvesting*, not content extraction. If you need PDF content, that's a different stage — `source_verification_agent` in real ARS, or a separate enrichment pass. Keeping the adapter narrow makes it composable: you can chain a content-extraction stage after the adapter without re-running the adapter.
</details>

## 5. Adapters are "language-neutral." What does that mean in practice?

<details>
<summary>Answer</summary>

The schema (`literature_corpus_entry.schema.json`) is JSON. The output (passport.yaml + rejection_log.yaml) is YAML. Both are language-agnostic. Anyone — Python, Go, JavaScript, even a Bash one-liner with `jq` — can produce a passport that ARS consumes. The only requirement is `python scripts/check_literature_corpus_schema.py <passport>` exits 0. This is a real ARS design decision documented at `scripts/adapters/README.md`: "Users are expected to write their own adapters for non-reference sources following the schema." Language neutrality is what makes that practical.
</details>
