# Interview intent and the reasons behind the rules

Read this before changing any prompt text. Each rule exists for a reason, and an edit that ignores the reason tends to break the interview quietly.

## What this kind of interview is for

A voice interviewer works through a fixed question bank with a respondent and captures each answer against its own question. The purpose is research: the answers feed a decision (in the Scott Dunn case, which guest information matters most to a travel consultant). It is not a free conversation and it is not a quiz.

The bank follows one thread. Early questions each ask for a real, recent event. The closing question asks for stated preference. The two are compared later, so what people did can be set against what they say they want.

## Why the rules exist

| Rule | Reason |
|---|---|
| Ask for a real, recent event | People report opinions that flatter their practice. A specific event shows what actually happened. |
| Read each question and follow-up word for word | Every respondent must hear the same wording, or the answers cannot be compared. |
| No examples, options or suggested causes | An example anchors the answer on the example. |
| Follow-ups in priority order, skipping any already answered, up to a cap | Keeps the call short and the data comparable. Priority order means the cap cuts the least important follow-up first. |
| Mark some follow-ups compulsory | Some follow-ups carry the question's whole purpose, and the agent will drop them unless told otherwise. |
| Never name a screen, system or feature | Naming one primes the respondent and leaks internal detail. |
| Short spoken turns, no markdown | A text-to-speech engine reads every word aloud. |
| No scoring or purpose leakage | Telling a respondent what you are after changes what they say. |
| Close with thanks and no further question | A closing question would start a new thread nobody planned to record. |
| Only `record_answer` once a question is finished | The captured value is everything said across the whole exchange, in the respondent's words. An early call stores a partial answer. |

## Where each rule lives

- **`agentPrompt`**: rules that apply to every question (tone, read as written, never say, between questions, tool use, closing, the override of the platform's "you decide how many follow-ups").
- **`agentFirstMessage`**: the fixed opening line.
- **Each `probeConfig.prompt`**: that question's purpose, its follow-up list and cap, and its own special rules. Nothing standing.

Keep each rule in one place. A rule copied into six probe prompts will drift when one copy is edited.

## Lessons from the Scott Dunn runs

Evidence: two call transcripts (December 2026). **Measured** means seen in a transcript. **Inferred** means a likely cause, not tested.

| Lesson | Evidence |
|---|---|
| "Ask AT MOST N follow-ups, skipping any already covered" let the agent stop as soon as an answer sounded plausible. It skipped a compulsory follow-up in one question and stopped a follow-up short in another. The fix was "ask N follow-ups, working down the list, each unless clearly answered", plus "compulsory" on the ones that carry the purpose, plus reserve follow-ups that only replace a covered one. | Measured in the first transcript. Cause inferred. |
| The platform's default prompt tells the agent to decide how many follow-ups to ask and stop once the brief is covered. That fights a fixed list, so `agentPrompt` must say it does not apply. | Default prompt text read directly. That it caused the early stop is inferred. |
| A closing question that builds a list needs explicit stages: build the list, then ask availability for each item, then the last follow-up. Without them the agent applied "What else?" to the main answer, named only the last item each time, shortened the availability question, and accepted "mostly" and "no" as answers. | Measured. |
| A follow-up that is confusing when heard ("What do you receive, or have to do, that doesn't help you sell?") made the respondent say it made no sense, twice, and the agent improvised explanations. Give one approved clarification line and forbid anything further. | Measured. |
| An unrelated or garbled reply (a single odd word) was treated as an answer and a follow-up was asked against it. Re-ask once before any follow-up. | Measured. |
| A vague count ("quite often") was accepted. Ask once for a rough number when a number is the point. | Measured. |
| Words crept into follow-ups ("in the end", "the information"). Say explicitly not to add or drop words, with an example. | Measured. |
| The closing ran to three sentences and the transcript showed no `end_call`. Say one short sentence and call `end_call` straight away. | Measured for the sentences. Whether `end_call` fired is unknown. |

## Testing an edit

The real test is a call transcript. Run two respondent variants and score each against the bank:

- **Variant A, clean**: a thorough respondent who lets every follow-up be reached in order. It checks that nothing is dropped.
- **Variant B, awkward**: answers that already cover follow-ups, a respondent who cannot recall an event, one who asks what a question means, one who says they do not use something a question assumes, one who names a person, one who asks the agent for its view, one who mentions a region, and one whose closing answer is very short. It checks the conditional rules.

Write a scripted answer for every turn, with the expected agent behaviour beside it, then score each question pass or fail by turn. A second chat can play the respondent from the same script.
