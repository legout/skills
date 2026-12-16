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

Write a rule and its exception together. For operational instructions keep input data, data types, unit, direction, key, granularity and relevant special cases; never give a shortened condition as a runnable example, and never carry a technical or time-bound variant over to another without saying so.

Fictional example: a reference *Shelf codes* owns the rule "a code is six digits, leading zeros included; the first two give the aisle", plus its exception "codes starting `00` are returns and have no aisle", each with its capture anchor and original location. The playbook *Find a shelf* states the starting question, links that reference for the exact rule instead of copying it, says when the returns variant applies, and ends with a check marked as an assumption to verify ("exactly one shelf per code") unless a passage supports it.

## Check claims against the passage

- Beside each material claim put the **exact** capture anchor and the original location. For the decisive rules, exceptions and examples, read the linked passage on its own: does it support the claim? A neighbouring table, a similar title or a clean `lint` is not enough. Without a clear passage, name the gap; never invent evidence.
- Before handover, compare every identifier you present as a source example in full at the cited place, leading zeros included. For a computed example attribute only the input to the source and name the calculation; mark synthetic values as such or leave them out. A plausible decoding proves no origin, and a summary never turns a guess into a fact. An expected result in a playbook's final check needs evidence or a label as an assumption to verify.
- An open contradiction cites both passages and is declared as `contradicts` ([formats](formats.md#relations)). Two different reference quantities, or an unsupported guess instead of a second statement, are no contradiction. Not documented is not counter-evidence.
