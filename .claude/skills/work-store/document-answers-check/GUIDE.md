> From [affaan-m/ECC](https://github.com/affaan-m/ECC) `rag-pipeline-reviewer` (229a81a, 2027-01-01, MIT,
> `../LICENSE-ECC.txt`). It was an agent: its standing orders and hand-offs to other agents are left out.

# Checking an AI that answers from documents

For a system that searches documents and gives the found pieces to a model (RAG).

## 1. Follow one real question through

The way the app builds the search, what comes back, what is cut to fit, and **the exact text the model receives**. Note
the store, the embedding model, how documents are cut, how many pieces, and whether a second model re-orders them.

## 2. Usual faults

- The first five pieces go in as they came: near-copies and half-related text crowd out the right one. Re-order or filter,
  and check that the order really changes on some questions.
- Nothing good is found and the model answers anyway. It should say it has not enough, or ask for the document.
- Sources named that the answer did not come from. Name only retrieved pieces.
- A whole document used as one search: topics near its end get lost. Search section by section and join the results.

## 3. Measure before trusting

A set of real questions with expected sources, kept with its score. At least: **is the answer supported by the pieces**
(faithfulness), **were the needed pieces found** (recall), **is what was found relevant** (precision). Score the same path
the app uses, with long and mixed inputs where real ones are, and languages and kinds of question apart. There is no magic
number: agree a floor and how far a score may drop. RAGAS is a free library for this; installing it needs a yes, and it
asks a model to judge, which costs calls.

## 4. Say

Go, go with conditions, or stop; the setup in a few lines; what is measured and what is not; one to three findings, each
with evidence, what the user of the app sees, and the smallest fix.
