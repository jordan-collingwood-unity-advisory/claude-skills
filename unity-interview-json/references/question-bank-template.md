# Question bank: input format and mapping to the JSON

A new bank arrives as a document in the format below (the Scott Dunn brief is the worked example). Map each part to the JSON field shown. If a part is missing, ask the user for it. Do not invent follow-ups, caps or purposes: a missing cap or purpose changes what data the interview collects.

## The bank document

```
Purpose of the interview            what it finds out, and what the answers decide
How the interview runs              mode, who the respondents are, the opening
Interviewer rules                   rules that apply to every question
Question n: <short internal title>
  Follow-ups allowed: N             the cap
  Ask: <text>                       read aloud
  Follow-ups, in priority order     numbered list
  Purpose (not read aloud)          what the question is for
  Interviewer notes                 conditional and special rules
```

## Mapping

| Bank part | Goes to | Notes |
|---|---|---|
| Purpose of the interview | `agentPrompt` "Purpose" section, softened into `description` for respondents | `description` is read by the respondent. Say what the conversation covers, not what the research decides. |
| How the interview runs | `agentPrompt` and `agentFirstMessage` | The opening line goes in `agentFirstMessage`, one or two sentences, and says the conversation is transcribed if the bank says so. |
| Interviewer rules, general | `agentPrompt` | Only rules that apply to every question. |
| Interviewer rules, client-specific (a name to always use, a topic never to raise) | `agentPrompt` "Never say" section | Name the client in the rule so a later bank swap removes it. |
| Question title | `variableName`, snake_case | |
| Ask | `text` | Word for word. It is read aloud. |
| Follow-ups allowed, follow-ups, purpose, interviewer notes | `probeConfig.prompt` | Use the skeleton below. |
| Question order | `id` and array order | `q1`, `q2`, ... unique and in order. |

`type` is `"dynamic_probe"` and `required` is `true` for every question unless the user supplies a sample of another type (see `json-structure.md`).

## Probe prompt skeleton

Use plain text with `\n` for line breaks. No standing rules in here; they belong in `agentPrompt`.

```
PURPOSE (never read aloud): <purpose from the bank>

Ask N follow-ups. Work down this list from the top. Ask each one unless the respondent has already clearly answered it in their own words; when one is covered, the next on the list takes its place:
1. <follow-up>
2. <follow-up>
...

SPECIFIC RULES:
- <one line per interviewer note>
- After the follow-ups, move on to the next question.
```

Pick the variant that matches the bank:

- **The cap equals the list length.** Use "Ask N follow-ups, in this order. Ask each one unless the respondent has already clearly answered it in their own words."
- **The cap is smaller than the list, and the bank marks some follow-ups as always asked.** Add a rule "Follow-up K is compulsory. Ask it even if the story already seems complete." If the cap can never reach it, name the compulsory follow-ups and list the rest as reserves: "Follow-ups 4 and 5 are reserves: use one only to replace an earlier follow-up that was already covered, never as an extra. Do not call record_answer until 1, 2 and 3 have each been asked or covered."
- **A follow-up only applies sometimes** (for example, skip one when the answer was not information). Put the condition in SPECIFIC RULES, one line each.
- **The question collects several instances** (for example, two examples, then a frequency). Open the prompt with "You are collecting TWO instances from this question, then asking about frequency." and make the frequency follow-up compulsory, asked only after the last instance. If a number is the point, add: ask once for a rough number if none is given.
- **A closing question that builds a list.** Use three stages: (1) ask the "what do you wish" follow-up even though the main answer has been given, then "What else?" naming every item so far, until they say there is nothing more or reach the maximum; (2) ask availability for each item in the bank's wording with the item named every time, re-asking once if the answer is not one of the allowed words; (3) the last follow-up, with one approved clarification line if it is confusing aloud.
- **A follow-up that is confusing when heard.** Add one approved rewording and tell the agent not to explain further. Flag it to the user, because it departs from "read as written".

## Checks before finishing a mapping

1. Every question has text, a cap, a list and a purpose. The cap is not larger than the list unless replacements are intended.
2. Every compulsory follow-up from the bank's notes is marked compulsory.
3. Every interviewer note appears as a SPECIFIC RULE on the right question, or in `agentPrompt` if it applies to all.
4. No probe prompt repeats a standing rule from `agentPrompt`.
5. Rules from the previous bank that no longer apply are deleted, not left beside the new ones. Search `agentPrompt` for the old client's name and any bank-specific wording.
6. `description` and `agentFirstMessage` match the new bank.
7. The validator passes.

## Adapting an existing assessment to a new bank

Replace `questions`, `description`, `agentFirstMessage`, and the client-specific parts of `agentPrompt` (the Purpose section, "Never say" client rules, and any wording that names the old client). Leave `id`, `settings`, `status`, `visibility`, `ownerEmail`, `deliveryMode`, `conversationMode`, `agentName`, `agentVoice` and timestamps alone. Keep the method sections of `agentPrompt` (how you speak, asking questions, between questions, tool calls, closing) unless the new bank genuinely changes them.
