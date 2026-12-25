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

dag classification -> selector for unlocking potetnial -> task selection based on history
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


def task_selection(
    potential_concepts,
    fetch_mastery,
    fetch_task,
    is_studied,
    is_never_mastered,
    consec_failures,
    fetch_prerequisites,
):
    """
    Selects tasks based on unlocking potential

    primary criterion - highest immediate unlocking potential
    secondary criterion - closest to mastery

    scenarios (order by precedence):
    - never mastered, never studied -> lesson
    - repeated failures -> targeted prereq review (only one selection in this case)
    - previously studied, never mastered -> review w/ more questions
    - previously mastered, subsequently forgotten -> quick review

    Parameters
    ----------
    potential_concepts : dict
        Dictionary of currently unlocked concepts, to how many concepts would unlock if mastered
    fetch_mastery : callable
        Function to fetch the latest mastery score of a concept
    fetch_task : callable
        Function to fetch the task associated with the concept and task type
    is_studied : callable
        Function to check if a user has studied a concept before
    is_never_mastered : callable
        Function to check if a user has ever mastered a concept before
    consec_failures : callable
        Function to how many consecutive failures a user has had with a concept
    fetch_prerequisites : callable
        Function to fetch a concepts prereqs.


    """

    queued_tasks = []
    sorted_concepts = sorted(
        potential_concepts,
        key=lambda id: (potential_concepts.get(id), fetch_mastery(id)),
        reverse=True,
    )

    # if learner is struggling on a concept, then focus on just that
    for concept in sorted_concepts:
        if is_studied(concept) and consec_failures(concept) >= 3:
            queued_tasks = [
                fetch_task(prereq, 'review+') for prereq in fetch_prerequisites(concept)
            ]
            if len(queued_tasks) == 0:
                queued_tasks = [fetch_task(concept, 'lesson')]
            return queued_tasks

    # otherwise, get top 3 reccomendations
    sorted_concepts = sorted_concepts[:3]

    for concept in sorted_concepts:
        if not is_studied(concept) and is_never_mastered(concept):
            queued_tasks.append(fetch_task(concept, 'lesson'))
        elif is_studied(concept) and is_never_mastered(concept):
            queued_tasks.append(fetch_task(concept, 'review+'))
        else:
            queued_tasks.append(fetch_task(concept, 'review'))

    return queued_tasks


def retrieve_tasks(recs, unlocked, fetch_tasks):
    mapping = {}
    for unlocked_c in unlocked:
        if unlocked_c not in recs:
            tasks = fetch_tasks(unlocked_c, 1)
            mapping[unlocked_c] = tasks

    return mapping
