# 00 - Requirements for Recur V1 POC

This document is updated as of 19/12/2026. It covers the boundary around the proof of concept.

## Functional Requirements

1. Allow a user to choose courses - aggregated on multiple concepts.
2. Allow a user to complete a diagnostic for said course
3. Provide marking throughout the diagnostic and all questions. For example, right/wrong indicator, along with an explanation.
4. A belief about the user's mastery on the concepts in the course is updated after the diagnostic.
5. After the diagnostic and mastery update, the system must classify each skill in a knowledge graph (DAG) as mastered, unlocked, locked.
6. Questions are given to the user based on what they need to do next to advance the DAG. These are served from the unlocked skills. Questions are encapsulated in a lesson or a review lesson
7. These questions update the per-skill BKT mastery, and propagates credit to prerequisites of the knowledge graph. The DAG is then re-classified.
8. Allow a user to see their mastery over time, showing the progression / trend.
9. Question attempts and task attempts must be logged. Tasks are an abstraction over lessons, reviews, quizzes, and diagnostics, which are aggregations of individual questions and/or sub-lessons.

## Non-Functional Requirements

1. Deterministic, rule-based marking.
2. Protect against code injection by never executing code, only comparing answers against expected values.
3. Storing user history and trajectories creates a profile of a learner, which comes under UK GDPR laws. The system must not store information for longer than it is needed and only the minimum data required for BKT and progress tracking (no PII), keyed by pseudonymous identifiers, with availability to remove all records for the user if requested.
4. All the learner profile updates (marking, BKT updates, etc) must run server-side. This helps with tampering (hidden answer keys, mastery forging), data pooling, and persistence.

## Out of Scope (POC)

- User/auth sign up
- Full CS curriculum
- Code execution sandbox
- LLM interactions
- Unbuilt BKT extensions
- Production cloud scaling - will be local
- Polished visual design and mobile/responsiveness. POC will use a minimal functional interface to focus on the engine
- Multi-step contextualised questions
- Child courses

## Changelog for requirements

14/12/2026 - First draft of functional requirements
15/12/2026 - Non functional requirements + out of scope done
15/12/2026 - Added in clarification on lesson -> questions, review -> questions, which can be seen in the relevant user flow
16/12/2026 - A user can enroll in multiple courses. Added mastery trend to FR. Added preqreuisite / child courses to out of scope POC. Added clarification on logging with tasks and questions. These decisions surfaced while designing ERD.
19/12/2026 - removed contexualised bkt extension from out of scope.
