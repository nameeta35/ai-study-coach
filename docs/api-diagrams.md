# MVP API flow diagrams

These diagrams illustrate the six [API contracts](api.md). Submission requests acknowledge a committed answer and grading job. On a transient model timeout with retries remaining, the worker records `retryable_failed` and the session endpoint still returns the saved answer.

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
    UI->>API: Submit answers and idempotency key
    API->>DB: Check ownership, question IDs and key
    alt New valid submission
        API->>DB: Commit attempt, answers and job together
        DB-->>API: Committed
        API-->>UI: 202 Accepted, attempt ID and pending
    else Identical replay
        API-->>UI: Existing attempt and current status
    else Same key with different answers
        API-->>UI: 409 Conflict
    end
```

### Milestone 2 proposal — grading after commit

The worker can claim a committed job independently of the HTTP response. The agent uses the [internal tools](api.md#internal-mcp-tools) only when it needs more context.

```mermaid
sequenceDiagram
    participant W as Python worker
    participant DB as PostgreSQL
    participant A as Evaluation Agent
    participant M as FastMCP
    participant S as Shared services
    W->>DB: Lease job and load saved inputs
    DB-->>W: Commit lease and release row lock
    W->>M: Launch with trusted attempt scope
    W->>A: Evaluate answers against authored rubric
    opt Additional context needed
        A->>M: Read via worker MCP client over stdio
        M->>S: Check scope and request lesson context
        S->>DB: Read authorized records
        DB-->>S: Scoped data
        S-->>M: Allowed fields
        M-->>A: Tool result
    end
    A-->>W: Structured assessment or error
    W->>M: Close subprocess
    alt Valid result and current lease
        W->>DB: Commit feedback and completed status
    else Error or invalid result with current lease
        W->>DB: Mark retryable_failed with backoff or failed at limit
    else Lease lost
        W->>W: Discard stale result
    end
```

React polls the session read in section 3. The API can return saved answers during a model outage. Scenario assignment in section 5 is a later milestone.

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
