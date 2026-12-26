# Phase 4: Evaluation engine

## Overview and objectives
Run a whole dataset through a model and save what happened.

## Concepts and workflow
A **run** is one pass over a dataset.
`load dataset -> build prompt -> generate -> record -> save results/<run_id>.json`

## Design decisions
- A failed case is recorded and the run continues.
- The run records dataset fingerprint, model settings and prompt version, so
  runs can be compared fairly.
- The expected answer is never sent to the model.

## Modules
`engine/runner.py`, `engine/models.py`, `engine/storage.py`.

## Dependencies
None added.

## Implementation steps
Add the engine, run the tests, then run the sample dataset.

## Expected output
`completed=6 errors=0` and the path of the saved file. This means six answers
were received, not that they are correct.

## Known limitations
Sequential, no resume after interruption, and no scoring until Phase 5.
