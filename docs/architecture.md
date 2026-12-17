# MVP architecture

## Functional requirements

| Feature | Planned behavior |
| --- | --- |
| Article library | List the starter article and the learner’s saved articles. Starting guided study saves the article to the learner’s library. |
| Guided session | Present an authored mental map and ordered recall prompts (three for the Kubernetes starter). Persist the session so the learner can resume it after refresh. |
| Active recall | Collect open-ended answers with the map hidden. Grade against an authored rubric and show feedback with one priority gap when identified. |
| Personalized scenario | Select an authored troubleshooting or design exercise based on the recall assessment. Learners who demonstrate understanding get a harder exercise. Grade their reasoning against the scenario rubric. |
| Follow-up review | After scenario grading, schedule a fresh question that tests the same concept in a different context. Accept one answer per scheduled review and show feedback in the session. |

## Architecture decisions

- Use React, TypeScript, and Vite for the frontend. Use a single learner-facing API with PostgreSQL for content, learner progress, and grading jobs.
- Keep starter maps, questions, rubrics, and scenarios authored. The hosted model returns structured assessments. Application code selects the scenario and schedules the review.
- Commit each submission and its grading job in one transaction before returning `202 Accepted`. A background worker grades the saved answer and persists the outcome. The session endpoint serves progress, results, and next activities.
- Keep grading outside the request path so the worker can scale independently of the API. FastAPI and the Python worker share application services. The worker runs separately from the web process.

## Milestone 2 proposal — asynchronous recall evaluation

The first agent grades recall answers. Scenario selection and review scheduling remain application decisions for later milestones. See the [tool contracts](api.md#internal-mcp-tools) and [grading sequence](api-diagrams.md#4-submit-recall-answers).

1. **Accept answers.** FastAPI verifies session ownership and question IDs. Commit the attempt, answers and a unique grading job together. Pin the question and rubric versions for reproducible retries. Return `202` without waiting for AI.
2. **Claim work.** Use PostgreSQL as the queue. Claim a due job with a short `FOR UPDATE SKIP LOCKED` transaction, record a lease token and expiry, then commit before calling the model. Reclaim expired jobs. Only the current lease holder may finalize an attempt.
3. **Evaluate.** The worker runs one Evaluation Agent using the OpenAI Agents SDK. Provide the saved answers, questions and authored rubric. The agent can request additional context through a Model Context Protocol (MCP) client. Grade against the rubric alone. Prior feedback may personalize explanations.
4. **Validate and save.** Validate structured output with Pydantic. Require one result per submitted question, no unknown or repeated IDs, a score from 0 to 1, nonempty feedback and at most one priority gap per attempt. Atomically store feedback and mark the job completed. A unique result per attempt prevents duplicate publication if a worker retries.

### Read-only context

Run a Python FastMCP server from the same backend package as a local subprocess over stdio. Start with one subprocess per evaluation and close it on completion or timeout. Bind the learner, session and attempt from trusted job context. Both FastAPI and MCP adapters call shared services that enforce ownership before repository access. The agent receives no database credentials or write tools. No public MCP listener is required.

Treat answers and retrieved text as untrusted data. Limit context size, tool calls, tokens and total elapsed time. Record timings, tool names, token counts and error categories without raw answers or prompts. On timeout, tool failure or invalid output, retain answers and use bounded retries with backoff. Expose `failed` once retries are exhausted.

### Evaluation before rollout

Compare the agent with a single structured model call on the same labeled answers. Include correct, partial, misleading and instruction-like answers. Measure agreement with human grades, missed misconceptions, cost per attempt and end-to-end p95. Exercise worker crashes, duplicate claims, invalid tool scopes and model outages.

## Non-functional requirements

- **Consistency.** After saving an article, the learner sees it in the library on refresh.
- **Availability during AI outages.** Learners can still open the library, save by starting study, open maps, and view completed work. Answers remain saved and the session shows pending or failed grading.
- **Safe write retries.** Use idempotency keys for session creation, recall and scenario submissions. Enforce one answer per review ID. Retrying the same request returns the existing record and current status. A grading retry uses the saved attempt and cannot create a duplicate follow-up review.
- **Bounded model calls.** Count tool round trips and model calls against the same job deadline.
- **Resumability.** Persist submitted answers, assessments, scenario attempts, and the current stage as each step completes.

### Initial latency targets

| Operation | p95 target | Measurement |
| --- | --- | --- |
| Load a mental map | < 200 ms | Session response containing the authored map. |
| Load recall questions | < 500 ms | Session response containing the prepared questions. |
| Acknowledge a submission | < 200 ms | Time to commit the answer and return `202 Accepted`. |
| Show knowledge-gap feedback | < 5 seconds | Submission to visible feedback, including worker wait, model latency, and status polling. Validate with the chosen model. |
| Return an assigned scenario | < 500 ms | Session read after recall grading has persisted the assignment. |

For the failure case, force a model timeout, refresh the session, and verify that the original answer and grading failure are still visible.
