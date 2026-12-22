# 00 - Requirements for Recur V1 POC

This document is updated as of 19/12/2026. It covers the boundary around the proof of concept.

## Functional Requirements

1. Allow a user to choose courses - aggregated on multiple concepts.
2. Allow a user to complete a diagnostic test for said course
3. Provide marking throughout the diagnostic and all questions. For example, right/wrong indicator, along with an explanation.
4. A belief about the user's mastery on the concepts in the course is updated after the diagnostic.
5. After the diagnostic and mastery update, the system must classify each skill in a knowledge graph (DAG) as mastered, unlocked, locked.
6. Questions are given to the user based on what they need to do next to advance the DAG. These are served from the unlocked skills. Questions are encapsulated in a lesson or a review lesson
7. These questions update the per-skill BKT mastery, and propagates credit to prerequisites of the knowledge graph. The DAG is then re-classified.
8. Allow a user to see their mastery over time, showing the progression / trend.
9. Question attempts and task attempts must be logged. Tasks are an abstraction over lessons, reviews, quizzes, and diagnostics, which are aggregations of individual questions and/or sub-lessons.
10. Questions must support distinct types:
    1. Predict: User predicts the result of a given expression or procedure by entering an answer
    2. Diagnose: The user identifies an error within a given procedure by selecting the erroneous line or the underlying mistake
    3. Fill in the gap: User completes a partially defined expression or procedurd by typing in the missing section
11. System must preresent questions using a minimal, language-independent programming notation (pseudocode)
12. System must provide dynamic autocomplete for the fill in the gap questions, deriving suggestions from identifiers and operators present in the question.
13. System must allow users to flag a question if they believe the answer has been incorrectly marked, but the result is still valid for the time being.
14. Syste must allow muiltiple valid answers to be associated with a question
15. System must record flagged questions against the corresponding question attempts
16. System must support predefined answer options for applicable prediction and diagnosis questions, allowing learners to select from a set

## Non-Functional Requirements

1. Protect against code injection by never executing code, only comparing answers against expected values.
2. Storing user history and trajectories creates a profile of a learner, which comes under UK GDPR laws. The system must not store information for longer than it is needed and only the minimum data required for BKT and progress tracking (no PII), keyed by pseudonymous identifiers, with availability to remove all records for the user if requested.
3. All the learner profile updates (marking, BKT updates, etc) must run server-side. This helps with tampering (hidden answer keys, mastery forging), data pooling, and persistence.
4. Marking must be deterministic, and independent of external AI services, with no submitted question requiring manual review before learner can progress
5. Notation used throughout must be consistent and minimise language-specific synctactic requirements, reducing prerequisite knowledge needed to interact with questions.
6. Autocomplete must provide synctactic assistance without revealing accepting answers.
7. Flagging a question must not alter the recorded correctness of an attempt or learner's mastery.

## Out of Scope (POC)

- User/auth sign up
- Full CS curriculum
- Code execution of learner-submitted code
- LLM interactions
- Unbuilt BKT extensions
- Production cloud scaling - will be local
- Polished visual design and mobile/responsiveness. POC will use a minimal functional interface to focus on the engine
- Multi-step contextualised questions
- Child courses
- AI-generated autocomplete suggestions
- Full interpreter or compiler for Recur notation
- Advanced scope-aware autocompletion

## Changelog for requirements

14/12/2026 - First draft of functional requirements
15/12/2026 - Non functional requirements + out of scope done
15/12/2026 - Added in clarification on lesson -> questions, review -> questions, which can be seen in the relevant user flow
16/12/2026 - A user can enroll in multiple courses. Added mastery trend to FR. Added preqreuisite / child courses to out of scope POC. Added clarification on logging with tasks and questions. These decisions surfaced while designing ERD.
19/12/2026 - removed contexualised bkt extension from out jof scope.
21/12/2026 - Formalised the three question types and their interactoins. Added requirements for minimal notation, dynamic autocomplete, multiple answers, question flagging. Refined the deterministic marking requirements to ensure uninterrupted learner progression
