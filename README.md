# Personalized AI Study Coach

An AI study coach for engineers to learn any technical concept with visualization, active recall exercises and practical engineering scenario simulator so that the learned concept can be used in daily engineering tasks.

## Inspiration

I’m building the Study Coach to help engineers understand a technical concept, remember it, and use it in their day-to-day work. Visual explanations make it easier to see how the pieces fit together. Active recall reminders prompt engineers to revisit a concept, and short tests ask them to explain it from memory. AI reviews their answers against a rubric and points out specific gaps in their understanding.

Practical engineering scenarios help reinforce what they’ve learned and give them practice applying it on the job. For example, after studying Kubernetes health checks, a learner can use the distinction between readiness and liveness to investigate why a service stopped sending traffic to some pods even though their containers kept running.

## MVP roadmap

| Milestone | Planned experience | Status |
| --- | --- | --- |
| 1. Open and resume a study session | Use a starter article start a session, view its authored mental map, and return to the same session after refreshing. | Completed |
| 2. Practice active recall | Submit three open-ended answers and see rubric-based feedback on one priority gap, when identified. |
| 3. Apply the concept | Work through an authored troubleshooting scenario selected from the recall assessment and get feedback on the reasoning. |
| 4. Review later | Answer a fresh question about the same concept in a different context. |

## Design

- [Architecture and requirements](docs/architecture.md)
- [Proposed API contracts](docs/api.md)
- [API flow diagrams](docs/api-diagrams.md)
