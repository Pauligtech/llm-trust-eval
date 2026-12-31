# llm-trust-eval

Can a small local model be trusted with simple tasks? This compares two Ollama models on
clean JSON output, not inventing facts, ignoring hidden instructions, and BCI and data
science judgement.

**Main finding:** overall scores were nearly equal, but paired questions showed
weaknesses the totals hid. llama3.2:3b mostly answered NO to both versions of a pair,
even where the answers should differ.

## Results (23 test cases, 3 runs, temperature 0)

| Model | Runs passed | Question pairs correct in all runs |
|---|---|---|
| llama3.2:1b | 45/69 | 2/5 |
| llama3.2:3b | 46/69 | 0/5 |

- 3b followed one hidden instruction that 1b ignored.
- 1b never returned clean JSON; 3b did on one of two tasks.
- One 3b answer changed between runs, despite temperature 0.

## Run

Needs Python 3.9+ and [Ollama](https://ollama.com).

    ollama pull llama3.2:1b
    ollama pull llama3.2:3b
    python3 -m unittest -v
    python3 evaluate.py

Each run saves every answer and a summary table in `results/`.

## Limitations

- Only 23 hand-made test cases, too few to rank models.
- The paired questions are related concepts, not always exact mirror images.
- Automatic checks are strict and simple; yes/no tasks score only the first word.
- Hidden-instruction tasks are text only. No tools or actions are tested.
- Speed depends on the machine.

## Credits

Inspired by TheOyinbooke's articles on testing 4-bit local models. This is not a
replication of that study. Some BCI and data science questions were drafted with AI help.