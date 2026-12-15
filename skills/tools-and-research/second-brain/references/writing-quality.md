# Writing for people and agents

Pages must make sense without the original conversation.

- Open with subject, scope and caveats. Descriptive headings, short paragraphs, lists or tables only where they help; no boilerplate sections.
- Separate source statements, observed results (with date and population), inferences (with premises), limitations and open questions, with evidence beside each claim.
- Keep numbers, units, ranges, names, identifiers, stable paths and original quotations exact. Readability never hides uncertainty. Date volatile numbers (`291 stars, as of 2026-06-30`) or point to where the live value lives; a bare count reads as true forever.
- A cross-source synthesis names its strongest objection and a check that could settle it, never an invented citation.
- Write prose in the wiki's configured language, whatever language this skill uses; machine-readable structure stays unchanged. Answer in the language of the question. Keep quotations, codes, identifiers and column names exactly as in the source, untranslated.
- One page per subject, not one per language: give it aliases (`page --alias`) for the terms readers search in the bundle's search languages, e.g. `Stückliste` with alias `bill of materials`. An alias is a search aid; a translated quotation is labeled as a translation and cites the original passage.
- Structure capture text with unique, descriptive headings (sections, tables, pages) without changing its wording, so later claims can point to the exact passage.
- Label derived summaries, translations and reading views and link the capture they derive from. Write them as notes or pages, never by editing a capture, and never copy a capture's hash into them.

## Rule, exception and check

Write the rule, its scope and exception under one heading. Name the task in the reader's words there, not only in a title, alias or link. Keep data types, units, direction and special cases. In a worked example show what must survive conversion (such as leading zeros), the exact input and the resulting text together. Never silently generalize a variant.

For a join, explain in one reference passage what one row on each side represents, how to assign a value to an individual item, the full key and where it is unique. Show why a plausible incomplete key fails: which rows match, how they multiply and how many should remain. Derive counts from cited data or mark them hypothetical. Link to this passage from the procedure; do not copy the rule.

Fictional example: a reference *Shelf codes* owns the rule "a code is six digits, leading zeros included; the first two give the aisle", plus its exception "codes starting `00` are returns and have no aisle", each with its capture anchor and original location. The playbook *Find a shelf* states the starting question, links that reference for the exact rule instead of copying it, says when the returns variant applies, and ends with a check marked as an assumption to verify ("exactly one shelf per code") unless a passage supports it.

## Check claims against the passage

- Beside each material claim put the **exact** capture anchor and the original location. For the decisive rules, exceptions and examples, read the linked passage on its own: does it support the claim? A neighbouring table, a similar title or a clean `lint` is not enough. Without a clear passage, name the gap; never invent evidence.
- Test the strongest counterexample in the source. Check every affected table cell across groups before generalizing a pattern. Preserve anomalies and ambiguity. Compare population, time range and what each date measures; an example outside a sample period proves neither membership nor a faulty interpretation.
- Keep hypotheses and unknown units or field meanings explicit even in summaries and instructions. On a rule change check cases either side of the new boundary and any continuing exception. Cite the new version for today's rule and the old one for historical decisions.
- Before handover, compare every identifier you present as a source example in full at the cited place, leading zeros included. For a computed example cite both the original input and the decisive rule or table at their exact locations. Separate the input, calculation and derived result; mark synthetic values as such or leave them out. A plausible decoding proves no origin, and a summary never turns a guess into a fact. An expected result in a playbook's final check needs evidence or a label as an assumption to verify.
- An open contradiction cites both passages and is declared as `contradicts` ([formats](formats.md#relations)). Compare binding statements about the same case and version. Typical behavior and a different sample are not a conflict. Not documented is not counter-evidence.
