# 00 - Requirements for Recur

This document is updated as of 14/12/2026. It covers the boundary around the proof of concept.

## Functional Requirements

- Allow a user to choose a course, which is aggregated on multiple concepts.
- Allow a user to complete a diagnostic for said course
- Provide deterministic marking throughout the diagnostic
- A belief about the users mastery on the concepts in the course is updated after the diagnostic.
- Based on mastery, a user is placed on a knowledge graph
- Questions are given to the user based on what they need to do next to advance the tree.
- These questions update the per-skill BKT mastery, and propagates credit to prequisites of the knowledge graph
