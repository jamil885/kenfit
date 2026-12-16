"""Conservative, advisory progression rules for completed resistance sessions.

The engine never edits a prescription or execution history. It only returns
review prompts. Automatic load increases are limited to fully completed,
load-prescribed sets with recorded effort; other modalities need their own
progression model rather than a fabricated kilogram recommendation.
"""


def _sets_are_complete(results):
    prescribed_sets = results[0].prescribed_sets
    if prescribed_sets is None or prescribed_sets < 1:
        return False

    expected = set(range(1, prescribed_sets + 1))
    actual = {result.set_number for result in results}
    if actual != expected or len(results) != prescribed_sets:
        return False

    first = results[0]
    return all(
        result.exercise_id == first.exercise_id
        and result.prescribed_sets == first.prescribed_sets
        and result.prescribed_reps == first.prescribed_reps
        and result.prescribed_weight_kg == first.prescribed_weight_kg
        for result in results
    )


def suggest(log):
    """Return review-only suggestions; never change a workout or its history.

    A 2.5% load step is a conservative default for the current MVP, not a
    universal prescription. The user must confirm technique, recovery and
    equipment increments before applying it.
    """
    grouped = {}
    for result in log.results:
        grouped.setdefault(result.position, []).append(result)

    suggestions = []
    for position, results in sorted(grouped.items()):
        first = results[0]
        complete = _sets_are_complete(results)
        reps_met = (
            first.prescribed_reps is not None
            and all(
                result.reps is not None
                and result.reps >= first.prescribed_reps
                for result in results
            )
        )
        effort_known = all(
            result.rpe is not None and result.rpe <= 8
            for result in results
        )
        actual_loads_valid = all(
            result.weight_kg is not None and result.weight_kg > 0
            for result in results
        )
        prescribed_load_valid = (
            first.prescribed_weight_kg is not None
            and first.prescribed_weight_kg > 0
        )

        eligible = (
            log.status == "completed"
            and complete
            and reps_met
            and effort_known
            and actual_loads_valid
            and prescribed_load_valid
        )

        if eligible:
            action = "review_increase"
            load = round(max(result.weight_kg for result in results) * 1.025, 2)
            reason = (
                "All prescribed sets and repetitions were completed with "
                "recorded RPE at or below 8."
            )
        else:
            action = "repeat_and_review"
            load = None
            reason = (
                "Do not increase load automatically: confirm completion, "
                "prescribed load, repetitions, effort and recovery first."
            )

        suggestions.append(
            {
                "position": position,
                "exercise_id": first.exercise_id,
                "action": action,
                "suggested_weight_kg": load,
                "reason": reason,
                "notice": (
                    "Advisory only. Confirm technique, pain-free execution, "
                    "recovery and available equipment increments before applying."
                ),
            }
        )

    return {"log_id": log.id, "suggestions": suggestions}
