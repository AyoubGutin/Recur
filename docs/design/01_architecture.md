# 01 - Architecture for Recur V1 POC

This document is updated as of 16/12/2026. It covers the architecture around the proof of concept.

## User Journey

Below diagrams are the typical interactions of a new and existing user navigating the platform.

### New User

A new user would have to take a diagnostic test, relevant to the enrolled course, in order for the system to gauge the existing level. This prioritises the concepts they may struggle with, and provide a more efficient and personalised learning environment. Once the diagnostic test has been completed, they would be placed on an estimated knowledge graph, and mastery for the tested concepts. The diagnostic test would not be comprehensive (covering all concepts in course), but will aim to maximise the surface area of concepts quizzed.

![User Journey New](../images/user_journey/user_journey_new_v1.png)

### Existing User

An existing user would have tasks pending based on their current knowledge graph, and mastery of concepts. The tasks queued are aimed to both progress the user in the course, whilst also retain knowledge of existing concepts they have worked on. Tasks can either be lessons, quizzes or reviews - though lessons and reviews are prioritised in the POC. Lessons are tasks which would be the users first gateway into the concept, providing explanations, interactions, and then questions. Reviews are tasks focusing solely on consolidating the previous lessons - so only questions. Once a task has finished, the mastery is updated through a propagation system, which would then flow into the knowledge graph. New tasks are queued afterwards, and the order of the current queued tasks may shift depending on the result of the task.

![User Journey Existing](../images/user_journey/user_journey_existing_v1.png)
.

## System Architecture - C4 Model

The [C4 model](https://c4model.com/) is a map of the system, starting from a high level of abstraction to lower levels of abstraction.

I have taken 3 out of the 4 diagrams, to represent the system, skipping the 4th level (code), which is better represented in the source code.

### Level 1 - Context

This is the starting point of the C4 model,. It shows how the software system fits into the 'world' around it. Since Recur does not rely on any external APIs, the context is just between the learner and the software system itself.

![C1](../images/c4/c1.png)

### Level 2 - Container

Looking at the system at a lower level of abstraction, the container diagram zooms into Recur, the data stores and applications inside it.

The learner interacts with Recur through a graphical user interface in a browser, which is served by the Python backend from local static assets (HTML, CSS JS). A front-end framework is not included in the prototype, as I would like it to be as lean as possible, focusing on the engine itself, instead of introducing bloat. The fastAPI framework is used in Python; it is a widely-adopted web framework (estabilishing endpoints for the services that the interface would rely on). It uses Pydantic for validatoin at the trust boundary, which is expanded more in level 3.

The database would utilise SQLite for the POC, as it is an industry standard relational database. There is zero setup required for local persistence, ACID transactions, and relational foreign keys. The repository abstraction layer (seen in level 3), makes migrating to other services straightforward.

![C2](../images/c4/c2.png)

### Level 3 - Components

Going down another levle of abstraction, the diagram decomposes the backend container of Recur.

There is an API router, through which the browser and backend communicate with, endpoints and validating payloads with Pydantic at the trust boundary, ensuring they conform with the estabilished interfaces.

- **Marking Service**: responsible for the deterministic marking when a user submits a question and task. It provides indicators of how well they did, as well as explanations.
- **Mastery**: responsible for updating the mastery of concepts through propagation. It calls on:
  - **BKT Engine**: holds the maths behind the BKT algorithm and machine learning.
  - **DAG Service**: holds all operations concering the knowledge graph
- **Task Selector**: responsible for determining a users next sequence of tasks
- **Data Access Layer**: all the services utilise this, providing a gateway to the database. It uses parameterised SQL from that the services supply.

![C3](../images/c4/c3.png)

## Data Model - ERD

NOT UDPATED FOR ERD V4
The final diagram zooms into the database, and shows what individual tables are composed of, and how they relate to each other, in order to form the database Recur relies on.

- the `learner` table does not have any PII for the POC
- each question is tracked through `question_attempts` which is consolidated in the `task_attempts` table. This enables the `mastery` trajectory. The `bkt_params` provides the parameters for the BKT model, for each concept. It is designed to be extensible.

![ERD](../images/schema/erd_v4.png)

## Future Extensions (Out of Scope for POC)

## Changelog

16/12/2026 - Added in the diagrams
16/12/2026 - Explanations for each diagram
20/12/2026 - A new table, that stored possible answers for a question, will be in ERD
