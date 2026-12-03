# Personalized AI Study Coach

An AI study coach for backend and platform engineers preparing for system design interviews.

## Inspiration

I’m building the Study Coach to help engineers understand a technical concept, remember it, and use it in their day-to-day work. Visual explanations make it easier to see how the pieces fit together. Active recall reminders prompt engineers to revisit a concept, and short tests ask them to explain it from memory. AI reviews their answers against a rubric and points out specific gaps in their understanding.

Practical engineering scenarios help reinforce what they’ve learned and give them practice applying it on the job. For example, after studying Kubernetes health checks, a learner can use the distinction between readiness and liveness to investigate why a service stopped sending traffic to some pods even though their containers kept running.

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
