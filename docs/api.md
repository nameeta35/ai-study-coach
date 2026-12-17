# MVP API contracts

The library, session creation and initial session read are implemented. Recall grading and internal MCP tools are proposed for Milestone 2. Scenario and review flows follow later. Local development uses the configured learner ID. Production requests must use the authenticated learner’s identity. The API scopes library entries, sessions, and reviews to that learner.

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

## Submit recall answers (proposed)

IDs below are abbreviated for readability. Use actual UUIDs from the session response.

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

The first submission returns `202 Accepted` with `{"recall_attempt_id":"recall_456","status":"pending"}`. Poll the session endpoint for feedback. Replaying an identical recall or scenario submission with the original key returns the saved submission and current status.

Reuse of the key with different answers returns `409 Conflict`. Reject an unknown or incomplete set of question IDs with `422` before creating a job. Return `404` for absent or inaccessible sessions.

### Polling for feedback

The proposed session response adds a `recall_attempt` object after submission. The original answers remain available to the owner on refresh. Poll with backoff while `pending` or `retryable_failed`. Stop on `completed` or `failed`. The worker owns retries. Refreshing the page never resubmits answers.

A separate one-question lesson could return this completed fragment.

```json
{
  "recall_attempt": {
    "recall_attempt_id": "recall_789",
    "status": "completed",
    "answers": {"q2": "Readiness failures restart the container."},
    "results": [
      {
        "question_id": "q2",
        "score": 0,
        "feedback": "Readiness controls traffic. Repeated liveness failures can trigger a restart."
      }
    ],
    "priority_gap": "readiness_vs_liveness"
  }
}
```

Return an empty results array until validation succeeds. Use `null` when there is no priority gap.

## Internal MCP tools

The worker supplies the scope when launching the server. All tools accept an empty object. The model cannot choose a learner, session or attempt. These tools add no REST routes. React continues to use FastAPI.

| Tool | Read-only result | Rollout |
| --- | --- | --- |
| `get_article` | Current article ID, title and source URL | Initial |
| `get_mental_map` | Authored concept explanations for this lesson | Initial |
| `get_recall_questions` | Ordered question IDs and text for this lesson | Initial |
| `get_recall_answers` | Saved answers keyed by question ID for this attempt | After answer persistence |
| `get_previous_evaluations` | Bounded list of previous completed feedback for this learner and lesson | After evaluation persistence |

Reject unexpected arguments. Deny missing or unauthorized scope without exposing record existence. Empty authorized history returns an empty list. See [worker responsibilities](architecture.md#read-only-context).

## Submit a follow-up answer

Send `{"answer":"I would check readiness and whether the pods are receiving traffic."}` to `PUT /reviews/review_789/answer`. The first accepted answer returns `{"review_id":"review_789","status":"pending"}`. Sending the same answer again returns the current status without another grading job. Sending different text after acceptance returns `409 Conflict` and preserves the original answer.
