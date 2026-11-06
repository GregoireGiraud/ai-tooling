# Bug Ticket Format

Use this format when the current behavior is defective or differs from the expected behavior. Start
with the shared rules in [common-format.md](common-format.md).

## Required content

After the title and `Summary` or `En bref`, include these three sections. Match the labels to the ticket language:

### Steps to reproduce / Comment reproduire

List the smallest reliable sequence that exposes the problem. If the user cannot reproduce it, say
so explicitly and ask whether the missing reproduction information blocks creation. Never invent a
step. Create only if the user accepts an explicit `non reproductible` state.

### Actual result / Résultat obtenu

State what actually happened, including the visible error or incorrect state. Keep observed facts
separate from an unverified root-cause hypothesis.

### Expected result / Résultat attendu

State the behavior that should have occurred. Use concrete, verifiable language.

When comparison improves understanding, actual and expected results may share one clearly
labelled table instead of repeating them under separate headings. Preserve their distinction and
the reproduction evidence; a proposed correction is not an observed result.

## Optional content

Add `Context` / `Contexte` when it explains the affected workflow or regression. Add `Evidence` /
`Preuves` only when the user provides screenshots, logs, videos, traces, or links. Match labels to
the ticket language:

```markdown
## Evidence / Preuves

- Screenshot / Capture: link or attachment supplied by the user
- Log : lien ou pièce jointe fourni par l'utilisateur
```

When available, also record `Environment` / `Environnement`, `Version`, `Frequency` / `Fréquence`,
`Impact`, `Regression` / `Régression`, or a related ticket. Do not guess these values. Add
`Verification criteria` / `Critères de vérification` only for a complex fix
where the expected result alone does not make regression coverage clear.

If a product decision is needed to determine the expected behavior, ask it during clarification and
keep the unresolved decision distinct from the bug facts. Do not create the issue while a material
expected behavior remains unknown.
