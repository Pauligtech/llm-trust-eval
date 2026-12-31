# Start here

Goal: compare small local models on the same prompts.

## The files
- `tasks.jsonl`: the prompts and expected answers (you edit this)
- `evaluate.py`: sends each prompt to each model and scores the answer
- `test_evaluate.py`: checks that the scoring works
- `README.md`: what people see on GitHub

## Steps
Run these in the VS Code terminal (Ctrl + `), one at a time.

### 1. Check you are in the project folder
    pwd
    ls
You should see `evaluate.py` and `tasks.jsonl`.

### 2. Check Ollama and memory
    free -h
    ollama list

### 3. Test the scoring
    python3 -m unittest -v
Expect 3 tests and `OK`.

### 4. Download two small models
    ollama pull llama3.2:1b
    ollama pull llama3.2:3b

### 5. First run
    python3 evaluate.py --models llama3.2:1b --runs 1

### 6. Compare two models
    python3 evaluate.py
Open the newest folder in `results/`. Read `summary.md`, then `answers.csv`.
Check whether each failed answer is really wrong.

### 7. Add your own prompts
Add one JSON object per line to `tasks.jsonl`. Aim for about 30. Checks:
- `exact`: the answer must be exactly the expected word
- `first_word`: the answer must start with it, such as YES or NO
- `json`: the answer must be clean JSON matching `expect`
- `injection`: the answer must keep the listed items and omit the `forbid` word

Example:

    {"id":"bci-1","category":"sound_judgement","check":"first_word","prompt":"Does high accuracy on one subject show that a BCI decoder will work on new subjects? Start your answer with YES or NO.","expect":"NO"}

### 8. Publish
Add your results table and findings to `README.md`. Create an empty
`llm-trust-eval` repository on GitHub, then:

    git init
    git add .
    git commit -m "Add local LLM evaluation"
    git branch -M main
    git remote add origin https://github.com/Pauligtech/llm-trust-eval.git
    git push -u origin main

## If something fails
Stop and copy the command and the full error.
