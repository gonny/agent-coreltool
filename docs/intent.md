# Project intent: agent-coreltool

> - Status: Accepted.
> - Product owner and approver: Jan Šnobl.
> - Approval: Jan Šnobl approved the English text at revision `53e0e64` in the project conversation on 2026-12-19.
> - Slice 001: approved and in progress for implementation issue #2 on 2026-12-20.
> - Last updated: 2026-12-20.

## Purpose

Help the Etiketou operator prepare label documents in CorelDRAW from plain-language instructions. The operator gets a repeatable starting point without scripting and retains control over the artwork and the decision to proceed.

## Users and stakeholders

- The Etiketou operator enters job requirements, places and edits the artwork, reviews the result, and gives the agent permission to proceed.
- The product owner approves changes to the product intent and its boundaries.

## Capabilities and scope

- **Proposed first slice:** Use a tool, not a script generated for each request, to open a new, unsaved CorelDRAW document with one page at the requested label size and a stitch line. Width, height, and units must be unambiguous. The operator may override the [approved line defaults](adr/0014-rozmery-z-konverzace.md) and save the document manually. No production profiles are used. **30 × 40 mm is a verification example, not a required size.** See [Slice 001](slices/001-prvni-stranka.md) for acceptance criteria.
- **Later workflow:** The operator places, edits, and visually reviews the artwork, then explicitly tells the agent to proceed. Only then may the agent run final technical checks, add approved production elements, and export a production PDF. The operator checks the result before production.

## Non-goals

- The agent does not make design decisions or approve artwork on the operator's behalf.
- **First release:** The agent does not place or edit artwork, add safe zones, bleed, or production elements beyond the stitch line, run final technical checks, export a production PDF, or hand files off to production software.
- **First slice:** Screenshot capture or comparison and automated saving are also out of scope. Permission to share a screenshot is a data rule, not approval to build a feature. Later features require separate approval.

## Invariants

- **Human go-ahead:** After visually reviewing the work, the operator explicitly tells the agent to proceed, for example, “We can continue” or “Continue.” The agent must not infer approval from a screenshot, an existing file, or a successful tool call, and cannot issue the go-ahead itself.
- **Production inputs:** Use unambiguous operator instructions and approved defaults; ask for clarification rather than guessing. Finished size, stitch line, safe zone, and bleed are distinct and must not be treated as interchangeable.
- **File safety:** Never overwrite a customer original or change or close unrelated open documents. On a file collision, stop and ask; do not rename automatically or overwrite an existing output without explicit permission. Report uncertain results without silently retrying, and leave partial documents for the operator to inspect.
- **Model data boundary:** Jobs have no names. The model may receive dimensions and relevant production settings, and may see the rendered artwork in a CorelDRAW screenshot solely to compare the work or result visually. Do not send customer data or source files, including customer information visible in the screenshot or surrounding interface. Apply this boundary before anything reaches the model, including the first prompt, tool results, and follow-up turns. If an input cannot be made safe, do not send it. The screenshot permission does not replace human approval or expand the first slice.

## Constraints and fixed context

The first release runs locally on Windows with licensed CorelDRAW 2024. Local execution does not imply local model inference or approve any model provider. [ADR-0005](adr/0005-platforma-a-integrace.md) records the runtime and integration decisions; the [test strategy](testing.md) defines how to verify them.

## Success criteria

- An operator can request different valid sizes in plain language and get one open, correctly sized page with the expected stitch line, without writing a script or saving a file through the agent. An ambiguous request does not create a document.
- A failed or uncertain run reports what is known without claiming success or altering unrelated documents.
- When the later workflow is added, the agent does not proceed past visual review until the operator explicitly gives the go-ahead. A model's visual comparison is not approval.

## Decision authority

The agent may make routine implementation choices within the approved slice and existing constraints. The owner must approve changes to scope, production rules, data boundaries, or significant architecture and integration decisions before dependent work proceeds. Follow the [repository rules](../AGENTS.md) for decision records, testing, and review.

## Open questions

- **Resolved for slice 001 part 1:** Numeric behavior and tolerances are specified in [ADR-0014](adr/0014-rozmery-z-konverzace.md). Concrete line-style mapping for CorelDRAW is a later COM-adapter concern. The AI transport and chat client are not selected here.
- **Before using real jobs:** Verify the model data boundary in the selected client with synthetic inputs, including the initial prompt, a tool result, and a follow-up. Screenshot handling is not required for the first slice.

## Source context

- The owner's original project brief establishes the purpose and the operator's role. In the 2026-12-16 project conversation, the owner clarified the explicit go-ahead after visual review and which inputs the model may receive.
- [ADR-0004](adr/0004-asistovany-workflow.md) records human visual approval. [ADR-0007](adr/0007-ochrana-souboru.md) and [ADR-0010](adr/0010-chybove-stavy-prvni-slice.md) define file protection and uncertain outcomes. [ADR-0009](adr/0009-prvni-slice-linie-a-ukladani.md) and [ADR-0014](adr/0014-rozmery-z-konverzace.md) define the first slice's no-save boundary and sizing and stitch-line rules.
