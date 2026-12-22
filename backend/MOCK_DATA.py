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


# Questions - placeholders
def predict(i, concept, question, answer, explanation):
    return Question(UUID(int=i), concept, question, answer, explanation, 'predict')


def diagnose(i, concept, question, line, reasons, explanation):
    return Question(
        UUID(int=i),
        concept,
        f'Select the first incorrect line or explain the mistake\n\n{question}',
        (str(line), f'line {line}', *reasons),
        explanation,
        'diagnose',
    )


def gap(i, concept, question, answers, explanation):
    return Question(
        UUID(int=i), concept, question, answers, explanation, 'fill-in-gaps'
    )


# For diagnosis the lines show a proposed solution or evaluation trace.
# The UI submits the line number as a string. Text matching is limited to
# the short reasons listed below. Unmatched prose needs review.
SEEDS = (
    predict(
        2001,
        SINGLE_ARGUMENT_BINDING,
        'A chat app opens a conversation. What value does room receive?\n'
        '\n'
        'openChat(room) = loadMessages(room)\n'
        'openChat(42)',
        ('42',),
        'The call supplies 42, so the app loads messages for room 42.',
    ),
    diagnose(
        2002,
        SINGLE_ARGUMENT_BINDING,
        'A thumbnail request is traced below.\n'
        '\n'
        '1  thumbnail(photo) = resize(photo, 80)\n'
        '2  thumbnail(17)\n'
        '3  → resize(80, 80)',
        3,
        ('photo should be 17', 'used the width as the photo id', 'wrong photo id'),
        'Line 3 replaces photo with the width. The call should be resize(17, 80).',
    ),
    gap(
        2003,
        SINGLE_ARGUMENT_BINDING,
        'Type the missing folder ID.\n'
        '\n'
        'sync(folder) = upload(folder)\n'
        'sync(31) → upload(____)',
        ('31',),
        'The folder supplied to sync is forwarded to upload unchanged.',
    ),
    predict(
        2004,
        POSITIONAL_ARGUMENT_BINDING,
        'A video player receives this call. At what second does playback start?\n'
        '\n'
        'play(video, start) = stream(video, start)\n'
        'play(83, 12)',
        ('12',),
        'The first argument identifies the video. The second sets the start time.',
    ),
    diagnose(
        2005,
        POSITIONAL_ARGUMENT_BINDING,
        'The app should send a message to Kai.\n'
        '\n'
        '1  send(to, text) = deliver(to, text)\n'
        '2  send("Kai", "Hello")\n'
        '3  → deliver("Hello", "Kai")',
        3,
        (
            'arguments are reversed',
            'the recipient and message are swapped',
            'swapped arguments',
        ),
        'Line 3 swaps the values. Kai is the recipient and Hello is the message.',
    ),
    gap(
        2006,
        POSITIONAL_ARGUMENT_BINDING,
        'Type the parameter name that sets the maximum number of results.\n'
        '\n'
        'search(query, limit) = take(matches(query), ____)\n'
        'search("trees", 5)',
        ('limit',),
        'The second argument binds 5 to limit. Using limit also works for other calls.',
    ),
    predict(
        2007,
        NESTED_FUNCTION_CALLS,
        'A feed shows the newest posts first. Which post appears at the top?\n'
        '\n'
        'newestFirst(feed) = [C, B, A]\n'
        'first(list) = the first item in list\n'
        'first(newestFirst(feed)) → ?',
        ('C',),
        'The inner call returns [C, B, A]. The outer call selects C.',
    ),
    diagnose(
        2008,
        NESTED_FUNCTION_CALLS,
        'A search box removes spaces at both ends, then counts characters.\n'
        '\n'
        '1  query = "  cat  "\n'
        '2  length(trim(query))\n'
        '3  → trim(7)\n'
        '4  → 7',
        3,
        ('length ran before trim', 'wrong order', 'counted spaces before trimming'),
        'Line 3 counts the untrimmed text. Trimming first leaves "cat", which has length 3.',
    ),
    gap(
        2009,
        NESTED_FUNCTION_CALLS,
        'Type the number passed to display.\n'
        '\n'
        'unread(inbox) = 6\n'
        'badge(n) = n + 1\n'
        'display(badge(unread(inbox))) → display(____)',
        ('7',),
        'unread returns 6. The badge adds 1 before display receives the value.',
    ),
    predict(
        2010,
        PASSING_FUNCTIONS_AS_ARGUMENTS,
        'onClick stores a function to run later. Which function is stored?\n'
        '\n'
        'save() = writeDraft()\n'
        'onClick(button, save)',
        ('save',),
        'The button stores save. Clicking the button will call it.',
    ),
    diagnose(
        2011,
        PASSING_FUNCTIONS_AS_ARGUMENTS,
        'The draft should be saved only after a click. onClick expects a function.\n'
        '\n'
        '1  save() = writeDraft()\n'
        '2  onClick(button, save())',
        2,
        (
            'save is called immediately',
            'save is called too early',
            'passed the result instead of the function',
            'save() should be save',
        ),
        'Line 2 calls save during setup. Pass save so the button can call it later.',
    ),
    gap(
        2012,
        PASSING_FUNCTIONS_AS_ARGUMENTS,
        'Type the function name that lets map shorten each title. map calls its first argument on each item.\n'
        '\n'
        'shorten(title) = first 20 characters of title\n'
        'map(____, titles)',
        ('shorten',),
        'map needs the function shorten so it can supply each title in turn.',
    ),
    predict(
        2013,
        RECURSIVE_BASE_CASE,
        'A folder contains no files. How many bytes does size return?\n'
        '\n'
        'size([]) = 0\n'
        'size(files) = bytes(first(files)) + size(rest(files)) for nonempty files\n'
        'size([]) → ?',
        ('0',),
        'The empty list matches the stopping case immediately. No file is read.',
    ),
    diagnose(
        2014,
        RECURSIVE_BASE_CASE,
        'Count the comments in a thread. An empty thread has no comments.\n'
        '\n'
        '1  count([]) = 1\n'
        '2  count(items) = 1 + count(rest(items)) for nonempty items',
        1,
        (
            'empty thread should return 0',
            'wrong base case',
            'counts an extra comment',
            'empty list should return zero',
        ),
        'Line 1 counts a comment that does not exist. Every thread will be overcounted by one.',
    ),
    gap(
        2015,
        RECURSIVE_BASE_CASE,
        'A search should report false when no matching file exists. Type true or false.\n'
        '\n'
        'found([]) = ____\n'
        'found(files) = matches(first(files)) or found(rest(files)) for nonempty files',
        ('false',),
        'An empty list has no match. Returning true would make every unsuccessful search succeed.',
    ),
    predict(
        2016,
        RECURSIVE_STEP,
        'A worker processes one queued job per call. How many jobs remain in the next call?\n'
        '\n'
        'run(0) = done\n'
        'run(n) = process one job, then run(n - 1) for n > 0\n'
        'run(4)',
        ('3',),
        'One job finishes before the next call, leaving three jobs.',
    ),
    diagnose(
        2017,
        RECURSIVE_STEP,
        'Each failed upload should consume one retry. Assume every upload fails.\n'
        '\n'
        '1  retry(0) = stop\n'
        '2  retry(n) = attempt upload, then retry(n) for n > 0',
        2,
        (
            'retry count never decreases',
            'same argument',
            'no progress',
            'n stays the same',
            'the counter never changes',
        ),
        'Line 2 passes the same retry budget back. Use retry(n - 1) to reach zero.',
    ),
    gap(
        2018,
        RECURSIVE_STEP,
        'A batch holds exactly 10 records. The starting count is a positive multiple of 10. Type the amount to subtract after a full batch.\n'
        '\n'
        'sync(0) = done\n'
        'sync(n) = upload one batch, then sync(n - ____) for n > 0',
        ('10', 'ten'),
        'Each call processes 10 records, so 30 remaining becomes 20, then 10, then 0.',
    ),
)

QUESTIONS: dict[UUID, Question] = {q.question_id: q for q in SEEDS}
