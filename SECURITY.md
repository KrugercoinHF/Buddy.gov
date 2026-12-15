# Security -- Boundaries that hold

Failure modes denied: shared credentials, unapproved spending, accidental publishing, silent permission changes, self-marked complete.

Controls:
- Explicit permissions per mission, R1 sandbox default
- External network attempts blocked + audited (EP07 lesson)
- Queue guard: stop command prevents new picks + stops worker safely, preserves state
- Credential revocation demonstrable, not dashboard colour
- First drill failures recorded, fixed, retested. Sign-off only after observed behaviour.

Commander authority must exist in code, not only ceremony.
