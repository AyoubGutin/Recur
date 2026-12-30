"""
Mock data

Iteration 1 - backed by in-memory dicts. Wanted to build the services reliant on the objects, without implementing the db first to test everything.

Question seed genned by OpenAI ChatGPT (Codex) for testing the initial implementation, baaed on Recur's existing documentation and question specs.

The decompostion of concepts into knowledge components is informed by Corbett and Anderson (1995, pp. 265-266).

to-do:

- finalise how users answer questions -> update docs and how to accomdate it

Reference:
    Corbett, A.T. and Anderson, J.R. (1995).
    Knowledge tracing: Modeling the acquisition of procedural knowledge.
    User Modeling and User-Adapted Interaction, 4(4), pp. 253-278.
    https://doi.org/10.1007/BF01099821

"""

from uuid import UUID

from backend.models.domain import Concept, ConceptHierarchy, Course, Question

# Below is all temp, and is an example of how the db would be structured.

# Course
PROGRAMMING_FOUNDATIONS = UUID(int=101)

COURSES = {
    PROGRAMMING_FOUNDATIONS: Course(
        course_id=PROGRAMMING_FOUNDATIONS,
        name='Programming Foundations',
        description='Develop a fundamental understanding of how programs represent data, perform computations, control execution, and manage complexity through abstractions.',
    ),
}

# Example of the concepts in the specifc course. Other courses can draw on these concepts, building onto higher levels.
SINGLE_ARGUMENT_BINDING = UUID(int=201)
POSITIONAL_ARGUMENT_BINDING = UUID(int=202)
NESTED_FUNCTION_CALLS = UUID(int=203)
PASSING_FUNCTIONS_AS_ARGUMENTS = UUID(int=204)
RECURSIVE_BASE_CASE = UUID(int=205)
RECURSIVE_STEP = UUID(int=206)

CONCEPTS: dict[UUID, Concept] = {
    c.concept_id: c
    for c in (
        Concept(
            SINGLE_ARGUMENT_BINDING,
            PROGRAMMING_FOUNDATIONS,
            'Single argument binding',
            'Trace how a function uses its input.',
        ),
        Concept(
            POSITIONAL_ARGUMENT_BINDING,
            PROGRAMMING_FOUNDATIONS,
            'Positional argument binding',
            'Match each argument to its parameter by position.',
        ),
        Concept(
            NESTED_FUNCTION_CALLS,
            PROGRAMMING_FOUNDATIONS,
            'Nested function calls',
            'Pass the result of an inner call to an outer call.',
        ),
        Concept(
            PASSING_FUNCTIONS_AS_ARGUMENTS,
            PROGRAMMING_FOUNDATIONS,
            'Passing functions as arguments',
            'Pass a function without calling it.',
        ),
        Concept(
            RECURSIVE_BASE_CASE,
            PROGRAMMING_FOUNDATIONS,
            'Recursive base case',
            'Choose what a recursive function returns when it stops.',
        ),
        Concept(
            RECURSIVE_STEP,
            PROGRAMMING_FOUNDATIONS,
            'Recursive step',
            'Choose the next input that moves recursion towards its base case.',
        ),
    )
}

# Example of the hierarchy with the given courses


def _build_hierarchy(
    rows: tuple[ConceptHierarchy, ...],
) -> dict[UUID, ConceptHierarchy]:
    hierarchy = {}
    pairs = set()
    for row in rows:
        pair = (row.concept_id, row.prereq_concept_id)
        if row.concept_h_id in hierarchy or pair in pairs:
            raise ValueError(
                'Duplicate hierachy ID or prequisite ID'
            )  # should be custom, move to exceptions, todo.
        if any(key not in CONCEPTS for key in pair):
            raise ValueError(
                'Unknown concept in hierarchy'
            )  # should be custom, move to exceptions, todo.

        pairs.add(pair)
        hierarchy[row.concept_h_id] = row
    return hierarchy


CONCEPT_HIERARCHY = _build_hierarchy(
    (
        ConceptHierarchy(
            UUID(int=301), POSITIONAL_ARGUMENT_BINDING, SINGLE_ARGUMENT_BINDING, 1.0
        ),
        ConceptHierarchy(
            UUID(int=302), NESTED_FUNCTION_CALLS, SINGLE_ARGUMENT_BINDING, 1.0
        ),
        ConceptHierarchy(
            UUID(int=303),
            PASSING_FUNCTIONS_AS_ARGUMENTS,
            POSITIONAL_ARGUMENT_BINDING,
            1.0,
        ),
        ConceptHierarchy(
            UUID(int=304), RECURSIVE_BASE_CASE, SINGLE_ARGUMENT_BINDING, 1.0
        ),
        ConceptHierarchy(UUID(int=305), RECURSIVE_STEP, RECURSIVE_BASE_CASE, 1.0),
    )
)


# Questions — one example of each interaction type.

SEEDS = (
    # Predict - typed answer
    Question(
        question_id=UUID(int=2001),
        concept_id=SINGLE_ARGUMENT_BINDING,
        type='predict',
        prompt='Which room ID is passed to loadMessages?',
        code=(
            (1, 'openChat(room) = loadMessages(room)'),
            (2, 'openChat(42)'),
        ),
        answer=('42', 'forty-two', 'forty two'),
        explanation=('The argument 42 replaces room in loadMessages(room).'),
    ),
    # Diagnose - select the underlying mistake
    Question(
        question_id=UUID(int=2005),
        concept_id=POSITIONAL_ARGUMENT_BINDING,
        type='diagnose',
        prompt='Why is the final step incorrect?',
        code=(
            (1, 'send(to, text) = deliver(to, text)'),
            (2, 'send("Kai", "Hello")'),
            (3, '→ deliver("Hello", "Kai")'),
        ),
        options=(
            (1, 'The message is missing'),
            (2, 'The arguments are reversed'),
            (3, 'The function runs twice'),
        ),
        answer=('The arguments are reversed',),
        explanation=(
            'The first argument is the recipient. '
            'The result should be deliver("Kai", "Hello").'
        ),
    ),
    # Fill-in-the-gap -keyboard input with dynamic autocomplete
    Question(
        question_id=UUID(int=2012),
        concept_id=PASSING_FUNCTIONS_AS_ARGUMENTS,
        type='fill-in-gaps',
        prompt='Type the function name that makes map shorten every title.',
        code=(
            (1, 'shorten(title) = first 20 characters of title'),
            (2, 'uppercase(title) = title in capital letters'),
            (3, 'map(____, titles)'),
        ),
        answer=('shorten',),
        explanation=('Pass shorten itself so map can call it on each title.'),
    ),
)

QUESTIONS: dict[UUID, Question] = {q.question_id: q for q in SEEDS}
