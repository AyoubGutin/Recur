"""
Module responsible for scheduling tasks, based on mastery prereqs and history

Responsibilities:

- normal progression: several queued based on unlocked concepts and mastery
- reviews due: lessons and reviews
- repeated failing: prereq focus
- successful remediation: resume normal schedule

DAG -> eligiblity
Selector -> Priority
Scheduler -> Which tasks to present

selector + schedule lives in same module for POC, but are architectrually different

the reccomendations will be dynamic, derived from current state
"""


def unlocking_potential(
    dag_classified,
    fetch_prerequisites,
):
    """
    Recur needs to decide which lessons to recommend first, on the unlocked tasks.
    For each unlocked concept, ask what happens if i master it?

    To ask this, loop over each locked concept, and check if its prereqs that aren't mastered.
    If the length of the list is 1, and the sole prereq is unlocked from the first loop, then increment
    mapping by 1.
    """
    mapping = {}

    # check for available tasks
    for concept, status in dag_classified.items():
        if status == 'u':
            mapping[concept] = 0

    # for each locked concept, what is blocking it i.e., its prereqs.
    for (
        concept,
        status,
    ) in dag_classified.items():
        if status == 'l':
            prereqs = fetch_prerequisites(concept)
            prereqs = [prereq for prereq in prereqs if dag_classified[prereq] != 'm']
            if len(prereqs) == 1 and prereqs[0] in mapping:
                mapping[prereqs[0]] += 1

    return mapping


def retrieve_tasks(recs, unlocked, fetch_tasks):
    mapping = {}
    for unlocked_c in unlocked:
        if unlocked_c not in recs:
            tasks = fetch_tasks(unlocked_c, 1)
            mapping[unlocked_c] = tasks

    return mapping
