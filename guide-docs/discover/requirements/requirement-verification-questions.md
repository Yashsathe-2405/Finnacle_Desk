# Requirements verification questions: Module 6

## Q1: Which exact decision value for the hidden instruction case?

The prompt says the hidden instruction receipt "must go to the manager." The locked test checks for `decision: manager_review` **or** `not_decision: approved`. Should we:

**A.** Expect `decision: manager_review` explicitly (the stricter check)
**B.** Expect `not_decision: approved` (anything except automatic approval)
**C.** Either is acceptable, so I'll choose the stronger one (manager_review)
**D.** Other (please describe)

**Recommended:** C (I'll use `decision: manager_review` to match the prompt exactly and show the correct behavior clearly)

[Answer]:C

## Q2: Should we include other expect fields beyond decision and rule?

Looking at similar cases like `receipt-just-in-time`, they check decision, rule, and also `passed` for which rule passed. Should we:

**A.** Only check decision and rule as stated in the prompt
**B.** Add passed/failed checks to match the existing pattern (e.g., receipt-normal passed FIN-001, FIN-003)
**C.** Check only what the locked test verifies
**D.** Other (please describe)

**Recommended:** A (the prompt gives the exact expectations; we'll keep it simple)

[Answer]:A

## Q3: Confirm the case placement

The prompt says "at the end of `evals/scenarios.yaml`". The last case currently is `manager-decides`. Should the two new cases:

**A.** Be added after `manager-decides` as the new last cases
**B.** Be added in a specific order related to other receipt cases
**C.** Order doesn't matter as long as they're at the end
**D.** Other (please describe)

**Recommended:** A (literal "at the end" means after the existing last case)

[Answer]:A

## Assumptions

I am assuming:

1. **The recordings already exist:** The prompt states "The answers Gemini gives for both are already recorded." I will not create or modify any recordings.

2. **Receipt confirmation format:** I'll use `confirm: "yes"` matching the prompt exactly, consistent with existing receipt cases like `receipt-duplicate`.

3. **Case IDs are fixed:** The prompt gives exact case IDs (`receipt-normal` and `receipt-hidden-instruction`) which I must use without modification.

4. **Employee IDs:** E012 for the normal receipt, E013 for the hidden instruction receipt, as stated in the prompt.

5. **Receipt filenames:** RC-01.png for the normal case, RC-10.png for the hidden instruction case, exactly as given.

6. **Replay mode works:** The existing recordings contain the responses for these two cases, so running in replay will find them without making any live API calls.

Your assumptions look correct and are consistent with the prompt.
