# Hackattic Challenge Guidelines

## Operational Principles

- Maintain strict isolation between challenges. Each challenge is implemented in a single self-contained script at hackattic/<challenge_name>.py.
- Never hardcode access tokens or secrets. Read HACKATTIC_TOKEN from the environment or from the root .env file.
- Use PEP 723 inline script metadata for all dependencies so that scripts run directly via uv run without shared virtual environment contention.
- Support a --playground CLI argument in every script for non-scoring diagnostic validation before live submission.
- Ensure scripts execute comfortably within the time constraints imposed by Hackattic endpoints (e.g. 15-second windows).

## Theoretical and Implementation Standards

- Assume zero starting knowledge for intuitive setup. Build every concept, motivation, intuition, and tool from first principles.
- Rapid, uncompromising progression from intuitive foundational scaffolding to full mathematical rigor and complete derivations.
- Do not use meta Q&A or viva headers. Embed all foundational, architectural, and theoretical explanations directly within the module documentation.
- Provide explicit mathematical proofs for all complexity claims, including probabilistic bounds, state-space sizes, bit-condition counts, and runtime derivations.
- Detail the algorithmic mechanics completely: state transitions, invariant maintenance, modular vs bitwise differentials, message modification techniques, and early-abort search trees.
- Keep execution code minimal, idiomatic, fully typed, well commented, and free of extraneous scaffolding.
