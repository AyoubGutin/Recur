"""references to the UUIDs in seed.sql, e.g. IDS[101] is the course's id."""

from uuid import UUID

SEEDED_NUMBERS = (
    *range(1, 3),  # learner
    *range(101, 102),  # course
    *range(201, 206),  # concept
    *range(301, 316),  # task
    *range(401, 406),  # bkt_params
    *range(501, 516),  # question
    *range(601, 617),  # question_answers
    *range(701, 707),  # task_attempts
    *range(801, 815),  # question_attempts
    *range(901, 919),  # mastery
)

IDS = {n: UUID(f'00000000-0000-0000-0000-{n:012d}') for n in SEEDED_NUMBERS}
