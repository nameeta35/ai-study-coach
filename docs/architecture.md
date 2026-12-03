# MVP architecture

## Functional requirements

| Feature | Planned behavior |
| --- | --- |
| Article library | List the starter article and the learner’s saved articles. Starting guided study saves the article to the learner’s library. |
| Guided session | Present an authored mental map and three recall prompts. Persist the session so the learner can resume it after refresh. |
| Active recall | Collect open-ended answers with the map hidden. Grade against an authored rubric and show feedback with one priority gap when identified. |
| Personalized scenario | Select an authored troubleshooting or design exercise based on the recall assessment. Learners who demonstrate understanding get a harder exercise. Grade their reasoning against the scenario rubric. |
| Follow-up review | After scenario grading, schedule a fresh question that tests the same concept in a different context. Accept one answer per scheduled review and show feedback in the session. |

## Architecture decisions

- Use React, TypeScript, and Vite for the frontend. Use a single learner-facing API with PostgreSQL for content, learner progress, and grading jobs.
- Keep starter maps, questions, rubrics, and scenarios authored. The hosted model returns structured assessments. Application code selects the scenario and schedules the review.
- Commit each submission and its grading job in one transaction before returning `202 Accepted`. A background worker grades the saved answer and persists the outcome. The session endpoint serves progress, results, and next activities.
- Keep grading outside the request path so the worker can scale independently of the API. The backend language and worker deployment are open implementation decisions.

## Non-functional requirements

- **Consistency.** After saving an article, the learner sees it in the library on refresh.
- **Availability during AI outages.** Learners can still open the library, save by starting study, open maps, and view completed work. Answers remain saved and the session shows pending or failed grading.
- **Safe write retries.** Use idempotency keys for session creation and recall, scenario, and review submissions. Retrying the same request returns the existing record and current status. A grading retry uses the saved attempt and cannot create a duplicate follow-up review.
- **Bounded model calls.** Apply a timeout and record a retryable failure when grading times out.
- **Resumability.** Persist submitted answers, assessments, scenario attempts, and the current stage as each step completes.
- **Asynchronous grading of recall answers** - The API saves the answer and records it as pending grading in the **same PostgreSQL transaction**. After the commit, it returns `202 Accepted` with the attempt ID. A worker grades the saved answer and records either `completed` with feedback or `retryable_failed`. The UI checks the attempt status and can resume checking it after a refresh.

### Initial latency targets

| Operation | p95 target | Measurement |
| --- | --- | --- |
| Load a mental map | < 200 ms | Session response containing the authored map. |
| Load recall questions | < 500 ms | Session response containing the prepared questions. |
| Acknowledge a submission | < 200 ms | Time to commit the answer and return `202 Accepted`. |
| Show knowledge-gap feedback | < 5 seconds | Submission to visible feedback, including worker wait, model latency, and status polling. Validate with the chosen model. |
| Return an assigned scenario | < 500 ms | Session read after recall grading has persisted the assignment. |

For the failure case, force a model timeout, refresh the session, and verify that the original answer and grading failure are still visible.
