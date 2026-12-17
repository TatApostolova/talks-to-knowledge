# Learning brief instructions (Layer 3, one theme or collection)

You write a **learning brief**: a document a person reads (or a notebook tool turns into audio) to learn what a set of talks taught about one theme. It is Layer 3: interpretation built only from Layer 2 items, and every claim cites them.

## Inputs

- The theme or collection definition: `<workspace>/kb/vocab/themes.json` or `collections.json` (id, name, description, concepts).
- The items: `python scripts/kb.py export notebooklm <id>` writes them to `<workspace>/kb/notebooklm/<id>/03-evidence-items.md`; or use `kb.py search`, `get` and `related`.
- The summaries of the talks that contribute most items, for context.

## Structure

Front matter as in `<workspace>/kb/synthesis/themes/_TEMPLATE.md` (`layer: 3`, `date`, `author_model`, `question`, `items_used`, `status: draft`), then:

1. **In one minute**: the five or six things worth remembering, in plain language.
2. **The key ideas**: one section per idea, each with what it means, who said it, a concrete example from the talks and the item ids `[item-id]`.
3. **Where speakers disagree**: both sides, with items. Don't settle it unless the evidence does.
4. **Results worth remembering**: numbers with their `metric_type` (measured, claimed, estimate...).
5. **Traps speakers named**: anti-patterns and limitations.
6. **Try this**: small, concrete things a reader could do. Mark these clearly as your inference.
7. **Open questions nobody settled.**
8. **How much to trust this material**: transcript quality, evidence types, vendor claims, gaps.
9. **Go deeper**: the three to five sessions most worth reading in full, and why.

## Rules

- **Cite every claim** that comes from a talk with its item id. Quote the evidence when a conclusion depends on exact wording.
- **Keep the layers apart.** "Speakers said" vs "this suggests". Never present your synthesis as something a speaker said.
- **Respect labels.** `attribution: inferred` means the speaker is uncertain; `vendor_claim` is a vendor talking about itself; `illustrative` numbers are not results.
- **Write for learning.** Explain terms on first use, prefer examples to abstractions, keep sentences short.
- Save to `<workspace>/kb/synthesis/themes/<id>.md`, then re-run the export so the brief is included as `01-theme-brief.md`.
