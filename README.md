# SDAIA Compliance Assistant
 
A bilingual (Arabic/English) assistant that helps a company's privacy team understand the Saudi Personal Data Protection Law (PDPL) and check whether a data-breach incident must be reported to SDAIA.
 
**Case:** own case. The trainer invited us to work on our own ideas.
 
> Educational project. The articles are short summaries, not the official text. All incidents and tickets are fictional. This is not an official SDAIA service and not legal advice.
 
## Overview
 
- Answers questions about the PDPL and its Implementing Regulation, and cites the article, for example `[R24.1]`.
- Checks a fictional incident record and explains whether SDAIA must be notified, and by when.
- Opens an internal ticket after the user confirms. A ticket never notifies SDAIA.
- Says it does not have enough information, or asks a question, instead of guessing.
 
**The LLM never makes the notification decision.** It extracts the fields. The Python function `check_breach_notification()` applies the rule in force: notify SDAIA within 72 hours of becoming aware of an incident that may cause harm.
 
## Workflow
 
```
Question
  → mask personal data, block prompt injection
  → extract fields (Pydantic)
  → law question:     hybrid search → grounded answer → Python citation check
  → incident question: get_incident → check_breach_notification (Python) → ticket if confirmed
  → answer in the user's language
```
 
## Technologies
 
Python, Google Colab, OpenAI (`gpt-4.1-mini` for the assistant, `gpt-4.1` for the judge), LangChain, ChromaDB, BM25, Hugging Face embeddings (`paraphrase-multilingual-MiniLM-L12-v2`), Pydantic, pandas and Gradio.
 
## Files
 
| File | Content |
|---|---|
| `SDAIA_Compliance_Assistant.ipynb` | The full project |
| `pdpl.py` | The only data file: article summaries, fictional incidents, tickets and safety helpers |
| `results/` | Evaluation cases, results of both runs and `runs.jsonl` |
 
Section IDs are real article numbers. `L20.1` is Article 20(1) of the Law and `R24.1` is Article 24(1) of the Implementing Regulation. `D24` is an October 2026 draft amendment that was not in force when checked in December 2026. It is kept in the file but never indexed.
 
## Setup and run
 
1. Open the notebook in Google Colab.
2. Add a secret named `OPENAI_API_KEY` (key icon in the left sidebar) and allow notebook access.
3. Run the cells in order. Upload `pdpl.py` when asked.
4. If the API limit stops the evaluation, run the same cell again later. Finished cases are kept.
 
No API key is stored in this repository.
 
## Evaluation results
 
28 cases, plus a 15-question retrieval check without an LLM. The 28 cases are 15 notification decisions labelled by hand, and 13 end-to-end questions covering the law, incidents, missing information, tool failure, out-of-scope requests and prompt injection.
 
**Notification decisions (Python only): 15/15.**
 
Paste the table printed by section 8.6 of the notebook here:
 
| Metric | Run 1 (semantic) | Run 2 (hybrid) |
|---|---|---|
| … | … | … |
 
**What changed between the runs:** the retrieval method, from semantic search only to hybrid search (semantic + BM25), with `k=4` in both. A pilot run showed that semantic search missed an Arabic question about withdrawing consent. `<What improved or got worse?>`
 
**Failed cases:** `<question, reason, and whether the fault is in retrieval, the model or the label>`
 
**Cost per 1,000 requests:** `<value>` USD, from measured tokens at `<input>` / `<output>` USD per million tokens (OpenAI pricing page, `<date>`). The LLM judge is not included.
 
## Safety
 
- Phone numbers, national IDs, emails and card numbers are masked before the text reaches the model.
- Known prompt-injection phrases are blocked, in Arabic and English.
- An answer that cites nothing, or cites an article that was not retrieved, is replaced by an "I do not have enough information" message.
- The incident record always wins over what the user claims.
 
## Limitations
 
- Covers selected articles only, as simplified summaries. Check the official text before acting.
- Whether an incident may cause harm is an input from the privacy team. The assistant does not assess it.
- The citation check proves that the article was retrieved, not that every sentence is faithful to it.
- Prompt-injection detection uses fixed patterns, so new wording can pass.
- There is no conversation memory. Each question must include the incident ID.
- The LLM judge is a larger model than the assistant, but its scores are still approximate.
- `gpt-4.1-mini` and `gpt-4.1` are scheduled to shut down on January 14, 2027. After that, change `MODEL` and `JUDGE_MODEL`.
 
## Future improvements
 
- **Computer vision:** detect personal data such as ID cards and faces in images and documents before they are shared.
- Cover the full Law, the data transfer regulation and SDAIA's guidelines.
- Update the rule in `check_breach_notification()` if the draft amendments are adopted.
- Add conversation memory and a web API with offline tests.
 
## Sources
 
- [Personal Data Protection Law, English text (Ministry of Investment)](https://misa.gov.sa/app/uploads/2025/08/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation, Arabic text (Umm Al-Qura)](https://uqn.gov.sa/details?p=23595)
- [October 2026 draft amendments (Clyde & Co summary)](https://www.clydeco.com/en/insights/2026/10/sdaia-publishes-draft-amendments-to-the-pdpl)
 
## Acknowledgment
 
This project was developed as part of the Developing Generative AI Solutions (AE-203) training program at [SDAIA Academy](https://github.com/SDAIAAcademy). The notebook structure and the helper functions `mask_pii` and `instruction_like` are adapted from the AE-203 course material.
 
