import assert from "node:assert/strict";
import test from "node:test";

import { demoRequest, resetDemo } from "../src/lib/demo";

type DemoPlan = {
  schedule: { workout_id: number }[];
};
type DemoWorkout = {
  id: number;
  name: string;
  exercises: { exercise_id: number }[];
};
type DemoExercise = {
  id: number;
  modality: string | null;
};

async function generateDemoSplit(split_type: string, days_per_week: number) {
  resetDemo();
  await demoRequest("/fitness-profile", "PATCH", {
    fitness_level: "intermediate",
    days_per_week,
    available_equipment: ["bodyweight"],
    preferred_discipline: "strength",
  });
  const plan = (await demoRequest("/recommendations/training-plan", "POST", {
    weeks: 1,
    split_type,
  })) as DemoPlan;
  const workouts = (await demoRequest("/workouts", "GET")) as DemoWorkout[];
  const exercises = (await demoRequest("/exercises", "GET")) as DemoExercise[];
  const workoutById = new Map(workouts.map((workout) => [workout.id, workout]));
  const exerciseById = new Map(
    exercises.map((exercise) => [exercise.id, exercise]),
  );

  return plan.schedule.map((day) => {
    const workout = workoutById.get(day.workout_id);
    assert.ok(workout, "scheduled workout must exist");
    return {
      name: workout.name,
      modalities: workout.exercises.map(
        (item) => exerciseById.get(item.exercise_id)?.modality,
      ),
    };
  });
}

const pushPatterns = [
  "horizontal_push",
  "vertical_push",
  "horizontal_adduction",
  "elbow_extension",
  "shoulder_abduction",
];
const pullPatterns = ["horizontal_pull", "vertical_pull", "elbow_flexion"];
const legPatterns = [
  "squat",
  "hinge",
  "unilateral_squat",
  "knee_flexion",
  "knee_extension",
  "hip_extension",
  "ankle_plantarflexion",
  "hip_abduction",
  "hip_adduction",
  "trunk_extension",
];

test("demo PPL sessions contain only their split movement patterns", async () => {
  const days = await generateDemoSplit("ppl", 3);
  assert.deepEqual(
    days.map((day) => day.name),
    ["Push · Sesión", "Pull · Sesión", "Legs · Sesión"],
  );
  assert.ok(
    days[0]!.modalities.every((value) => pushPatterns.includes(value || "")),
  );
  assert.ok(
    days[1]!.modalities.every((value) => pullPatterns.includes(value || "")),
  );
  assert.ok(
    days[2]!.modalities.every((value) => legPatterns.includes(value || "")),
  );
});

test("demo Bro Split separates chest, back, shoulders, legs and arms", async () => {
  const days = await generateDemoSplit("bro_split", 5);
  assert.deepEqual(
    days.map((day) => day.name),
    [
      "Chest · Sesión",
      "Back · Sesión",
      "Shoulders · Sesión",
      "Legs · Sesión",
      "Arms · Sesión",
    ],
  );
  const broPatterns = [
    pushPatterns,
    ["horizontal_pull", "vertical_pull"],
    ["vertical_push", "shoulder_abduction"],
    legPatterns,
    ["elbow_flexion", "elbow_extension"],
  ];
  days.forEach((day, index) => {
    assert.ok(day.modalities.length > 0);
    assert.ok(
      day.modalities.every((value) =>
        broPatterns[index]!.includes(value || ""),
      ),
    );
  });
});
