# KenFit Cycle

KenFit Cycle is an optional, user-controlled menstrual-cycle and wellbeing feature.
It is disabled until the user explicitly enables it. It is not required to use
KenFit's regular training or nutrition features.

## Current behavior

- Stores the user's average cycle and period lengths.
- Stores self-reported period start/end dates.
- Stores daily symptoms, energy (1–5), and pain (0–5).
- Estimates a calendar phase from the latest reported period and the configured
  average cycle length.
- Returns training suggestions from the current day's self-reported wellbeing.
- Returns general nutrition reminders; it does not calculate phase-specific
  calorie or macronutrient targets.
- Never edits a workout, training plan, fitness goal, calories, or macros.

The estimated phase is informational only. The recommendation engine does not
use the estimated phase as a reason to increase or reduce training intensity.
It uses current-day energy, pain, and symptom entries. If there is no current
wellbeing entry, the recommendation is flexible rather than prescriptive.

## API

All routes require the authenticated user:

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/cycle/settings` | Read opt-in settings |
| PUT | `/cycle/settings` | Enable/disable and set average lengths |
| GET | `/cycle/overview` | Read estimated cycle overview |
| GET | `/cycle/recommendations` | Get wellbeing-led recommendations |
| GET / POST | `/cycle/periods` | List/create period entries |
| PATCH / DELETE | `/cycle/periods/{period_id}` | Update/delete an owned period |
| GET / POST | `/cycle/daily-logs` | List/create daily wellbeing entries |
| PATCH / DELETE | `/cycle/daily-logs/{log_id}` | Update/delete an owned daily entry |
| DELETE | `/cycle/data` | Delete all Cycle settings and entries |

Every data query is scoped to the authenticated user. The cycle tables use
foreign keys with cascading deletion when the user account is deleted.

## Privacy and limitations

Cycle information is sensitive health-related data. Access is authenticated and
records are scoped by user ID. Disabling the feature stops recommendations but
does not erase existing records; the user can explicitly delete all Cycle data.

Calendar phase estimates are not hormone measurements, ovulation confirmation,
medical diagnoses, or contraceptive guidance. Irregular cycles, hormonal
contraception, pregnancy, postpartum changes, and other factors may make a
calendar estimate unsuitable. Training suggestions are optional guidance based
on self-reported wellbeing, not medical advice.

The current nutrition guidance is intentionally general. Phase-specific
nutrition changes should not be introduced without appropriate evidence and
review by qualified nutrition/health professionals.
