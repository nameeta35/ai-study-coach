# Personalized AI Study Coach

An AI study coach for backend and platform engineers preparing for system design interviews.

## Inspiration

While studying distributed systems and preparing for interviews, I could follow a technical article and still struggle to explain the concept from memory or apply it to an unfamiliar incident. I wanted a way to keep the articles I studied, see which ideas I could explain on my own, and practice the ones I was still getting wrong.

The first lesson uses Kubernetes health checks. If a learner confuses readiness with liveness, the coach assigns a checkout incident where pods stop receiving traffic while restart counts stay flat. A later review asks them to apply the same distinction in a different service.

## MVP roadmap

| Milestone | Planned experience |
| --- | --- |
| 1. Open and resume a study session | Find the Kubernetes starter article, start a session, view its authored mental map, and return to the same session after refreshing. |
| 2. Practice active recall | Submit three open-ended answers and see rubric-based feedback on one priority gap, when identified. |
| 3. Apply the concept | Work through an authored troubleshooting scenario selected from the recall assessment and get feedback on the reasoning. |
| 4. Review later | Answer a fresh question about the same concept in a different context. |

The Kubernetes flow comes first. The pilot expands to HTTP/2 vs. HTTP/3 and adds external bookmarking, tags, and library search. Automatic article-to-map generation, gap-based reading recommendations, and a browsable knowledge graph are future work.

## Design

The planned system uses a React frontend, one learner-facing backend API, PostgreSQL, and a background grading worker. The API saves answers before grading, so learners can return to saved work while feedback is pending.

- [Architecture and requirements](docs/architecture.md)
- [Proposed API contracts](docs/api.md)
