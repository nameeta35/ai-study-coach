# MVP API contracts

**Status: Proposed.** These six endpoints support the first study flow. Each request uses the signed-in learner’s identity. The API scopes library entries, sessions, and reviews to that learner.

| Feature | Endpoint | Input | Output | PostgreSQL resources |
| --- | --- | --- | --- | --- |
| Article library | `GET /articles` | Signed-in learner | `200 OK` with starter and saved articles | `articles`, `library_entries` |
| Start guided study | `POST /sessions` | `article_id`, `Idempotency-Key` header | `201 Created` with `session_id`. Also saves the article to the library. | `articles`, `study_sessions`, `library_entries` |
| Resume and view feedback | `GET /sessions/{session_id}` | `session_id` | `200 OK` with the stage, relevant content, grading status, and available feedback | `study_sessions`, `study_content`, `recall_questions`, `recall_attempts`, `recall_answers`, `scenario_assignments`, `scenarios`, `scenario_attempts`, `reviews`, `review_questions` |
| Active recall | `POST /sessions/{session_id}/recall-attempts` | Answers keyed by question ID, `Idempotency-Key` header | `202 Accepted` with `recall_attempt_id` and `pending` status | `study_sessions`, `recall_questions`, `recall_attempts`, `recall_answers`, `grading_jobs` |
| Engineering scenario | `POST /sessions/{session_id}/scenario-attempts` | Written response, `Idempotency-Key` header | `202 Accepted` with `scenario_attempt_id` and `pending` status | `scenario_assignments`, `scenario_attempts`, `grading_jobs` |
| Follow-up review | `PUT /reviews/{review_id}/answer` | `review_id`, written answer | `202 Accepted` on first submission, current grading status on an identical repeat, or `409 Conflict` if a different answer has already been saved | `reviews`, `grading_jobs` |

## Start and resume

Start a session with `POST /sessions`, an `Idempotency-Key` header, and a body such as `{"article_id":"6138fc2e-e324-4f9f-b260-2863725a5261"}`. On success the API returns `{"session_id":"session_123"}`. Repeating the same request with the same key returns the existing session.

`GET /sessions/session_123` initially returns the mental map and `recall_questions`, an ordered array of `{id, question_text}` objects. Use the returned UUIDs as answer keys. The number of prompts varies by article. After a submission, the same endpoint returns its grading status. When grading completes, the snapshot includes feedback and whatever is ready next: an assigned scenario, a review date, or a due review prompt with its ID.

## Submit recall answers

```http
POST /sessions/session_123/recall-attempts
Content-Type: application/json
Idempotency-Key: recall-123
```

```json
{
  "answers": {
    "q1": "Liveness failures can trigger a container restart.",
    "q2": "Readiness failures also restart the container.",
    "q3": "I would inspect probe events and restart counts."
  }
}
```

The first submission returns `202 Accepted` with `{"recall_attempt_id":"recall_456","status":"pending"}`. The UI can poll the session endpoint for feedback and the assigned scenario. Replaying an identical recall or scenario submission with the original key returns the saved submission and current status.

## Submit a follow-up answer

Send `{"answer":"I would check readiness and whether the pods are receiving traffic."}` to `PUT /reviews/review_789/answer`. The first accepted answer returns `{"review_id":"review_789","status":"pending"}`. Sending the same answer again returns the current status without another grading job. Sending different text after acceptance returns `409 Conflict` and preserves the original answer.
