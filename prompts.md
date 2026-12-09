# Coding Agent Prompts

Use these prompts with the local CLI or the deployed proxy.

## Debug an Error

```text
Explain why this error occurs and suggest the smallest safe fix.
```

## Review a File

```bash
python agent.py --file src/app.py "Review this file for bugs, security risks, and unclear code"
```

## Debug a Test Failure

```bash
python agent.py --file tests/test_app.py --file src/app.py "Identify the root cause of this failing test and suggest a fix"
```

## Explain Code

```bash
python agent.py --file src/app.py "Explain this code to a junior developer"
```

## Pipe a Prompt

```bash
cat problem.txt | python agent.py --file src/app.py
```

## Prompt Writing Tips

- State the expected behavior and actual behavior.
- Include only relevant files.
- Ask for a root-cause explanation before a suggested fix.
- Specify constraints such as language, framework, or compatibility requirements.
- Ask the assistant to distinguish certainty from assumptions.
