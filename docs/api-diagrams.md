# MVP API flow diagrams

These diagrams illustrate the six [proposed API contracts](api.md). Submission requests acknowledge a committed answer and grading job. If the model times out, the worker records `retryable_failed` and the session endpoint still returns the saved answer.

## 1. Open the article library

`GET /articles`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    UI->>API: Open library
    API->>DB: Read starter articles and learner’s saved entries
    DB-->>API: Article list and saved status
    API-->>UI: 200 OK with articles
```

## 2. Start a guided study session

`POST /sessions`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    UI->>API: Send article ID and idempotency key
    API->>DB: Create session and save article in one transaction
    DB-->>API: Commit and return session ID
    API-->>UI: 201 Created with session ID
```

Repeating the same request with the same key returns the existing session.

## 3. Resume a session or check feedback

`GET /sessions/{session_id}`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    UI->>API: Load session
    API->>DB: Read saved session state
    DB-->>API: State and relevant content
    API-->>UI: 200 OK with session snapshot
```

The UI uses this same read to load the mental map or recall questions, restore progress, and poll while grading is pending.

## 4. Submit recall answers

`POST /sessions/{session_id}/recall-attempts`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    participant W as Grading worker
    participant M as Hosted model
    UI->>API: Submit answers and idempotency key
    API->>DB: Save recall submission and grading job together
    DB-->>API: Commit
    API-->>UI: 202 Accepted with pending status
    W->>DB: Claim job and load answers and rubric
    W->>M: Grade recall answers
    M-->>W: Feedback and priority gap if identified
    W->>DB: Save feedback and selected scenario together
```

The worker selects an authored scenario based on the assessment. The UI retrieves feedback and the assignment through the session endpoint.

## 5. Submit a scenario response

`POST /sessions/{session_id}/scenario-attempts`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    participant W as Grading worker
    participant M as Hosted model
    UI->>API: Submit scenario response and idempotency key
    API->>DB: Save scenario submission and grading job together
    DB-->>API: Commit
    API-->>UI: 202 Accepted with pending status
    W->>DB: Claim job and load response and rubric
    W->>M: Assess the learner’s reasoning
    M-->>W: Structured feedback
    W->>DB: Save feedback and schedule one review
```

The session endpoint returns the feedback and review date. When the review is due, it also returns the prompt and review ID.

## 6. Submit a follow-up answer

`PUT /reviews/{review_id}/answer`

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as Backend API
    participant DB as PostgreSQL
    UI->>API: Submit answer for review ID
    API->>DB: Check and save first answer atomically
    alt First submission
        DB-->>API: Commit answer and grading job
        API-->>UI: 202 Accepted with pending status
    else Identical answer
        DB-->>API: Existing grading status
        API-->>UI: Return current status
    else Different answer
        DB-->>API: Review already answered
        API-->>UI: 409 Conflict
    end
```

The worker grades the saved answer and writes feedback to the review record. The result appears in the session snapshot.
