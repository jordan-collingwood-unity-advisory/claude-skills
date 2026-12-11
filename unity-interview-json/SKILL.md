---
name: unity-interview-json
description: Edit, fix or adapt the assessment JSON for the Unity assessment platform's voice interviewer (agentPrompt, agentFirstMessage, probeConfig prompts, question banks). Use for any change to that JSON, a new question bank, or a fix after reading an interview transcript, even if the user only says "update the interview" or "the agent skipped a follow-up".
---

# Unity interview JSON

The Unity assessment platform runs a voice interview from one JSON file. The agent's behaviour lives in long text fields inside it, so a bad edit either breaks the file or quietly changes how every call runs, with no error. This skill keeps edits safe and keeps the interview doing what it was built for.

## Read first

- [references/json-structure.md](references/json-structure.md): every field, what it controls, what is observed and what is unverified, and the editing rules. Read it before any edit.
- [references/interview-intent.md](references/interview-intent.md): what the interview is for, why each rule exists, and lessons from real calls. Read it before changing any prompt wording.
- [references/question-bank-template.md](references/question-bank-template.md): the bank format and how each part maps to a field. Read it when a new or changed question bank arrives.
- [references/agent-prompt-template.md](references/agent-prompt-template.md): the tested `agentPrompt` with client placeholders. Read it when writing or replacing `agentPrompt`.

## Steps

1. **Identify the job.** A fix after a transcript, a small edit, or a new question bank. A new bank is complete only when every question has text, a follow-up cap, a follow-up list and a purpose. If anything is missing, ask for it; do not invent it.
2. **Read the JSON file itself**, never rely on memory of it. Note which fields are client-specific and which are method.
3. **Save it beside its bank.** The JSON lives in a `platform/` folder inside the folder holding the question bank it was built from, named for the interview (`platform/type_a.json`), unless the project's README or `CLAUDE.md` names another place. A JSON exported from the platform or pasted in is saved there before the first edit, and work out which bank it matches by comparing question texts. Edit that one file in place; git keeps its history.
4. **For a transcript fix**, score each question against the bank: follow-ups asked against allowed, order, compulsory ones, wording read as written, anything the agent should not have said. Keep measured findings apart from inferred causes, and say which is which. Fix the cause in the prompt text, in the one place the rule lives.
5. **State each edit and why before making it.** Change one field at a time by exact string replacement. Run the validator after each edit:

   ```
   python -I ~/.claude/skills/unity-interview-json/scripts/validate_assessment.py <path-to-json>
   ```

   Fix every error before the next edit. Treat each warning as something to read and justify. If the project has its own check of the JSON against the bank (such as a coverage build), run it too.
6. **Stop at the edge of what is verified.** Anything beyond what `json-structure.md` marks as observed (another question type, skip logic, `settings`) needs a sample or the platform schema from the user first. Ask for it.
7. **Report in plain terms**: a table of fields changed and why, what was measured, what is inferred, what is untested, and the decisions left for the user, numbered with a recommendation.

## Done when

- The JSON is saved in the `platform/` folder beside its bank.
- The validator reports no errors.
- Every changed field is listed with its reason.
- Anything unverified is named as unverified.
- If `agentPrompt` changed, the user has the plain-text version to paste, because builder tools cannot set that field.
- The edit has been tested by a call transcript, or the report says plainly that it has not.
