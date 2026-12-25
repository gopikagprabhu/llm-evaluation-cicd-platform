# Phase 3: Datasets and test cases

## Overview and objectives
Store test cases as versioned files and reject bad data before evaluation.

## Concepts and workflow
A **test case** is a question plus its expected answer. A **fingerprint** is a
hash showing whether two runs used identical data.
`file -> loader -> validation -> Dataset`

## Design decisions
Files live in Git, so changes are reviewable. Unknown fields are rejected to
catch typos. Case order is part of the fingerprint.

## Modules
`datasets/models.py`, `datasets/loader.py`; data in `data/datasets/`.

## Dependencies
None added.

## Implementation steps
Add the package and sample data, run the tests, then validate the sample.

## Expected output
`python -m llm_eval dataset data/datasets/sample_qa.json` prints
`name=sample_qa version=1.0.0 cases=6` and a fingerprint.

## Known limitations
JSON and JSONL only. The sample is for wiring checks and is too small to judge
a model.
