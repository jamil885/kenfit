import type {
  Profile,
  Workout,
  Plan,
  Exercise,
  Food,
  Meal,
  Weight,
  WorkoutLog,
  Macros,
  FoodNutrients,
  FoodPortion,
  LogInput,
  SetInput,
} from "../types";
import { today } from "./utils";
export const demoUser = {
  id: 1,
  name: "Kenji",
  email: "demo@kenfit.app",
  is_active: true,
};
const meta = (id: number, name: string) => ({
  id,
  name,
  description: null,
  owner_id: null,
  source: "SYSTEM",
  visibility: "platform",
  parent_id: null,
  is_active: true,
  created_at: "2026-10-01T12:00:00Z",
});
let profile: Profile;
let exercises: Exercise[];
let workouts: Workout[];
let plans: Plan[];
let foods: Food[];
let meals: Meal[];
let weights: Weight[];
let logs: WorkoutLog[];
let target: Macros;
let counter = 50;

const DEMO_MODALITIES: Record<string, string> = {
  "Sentadilla corporal": "squat",
  "Flexión inclinada": "horizontal_push",
  "Puente de glúteos": "hip_extension",
  "Bird dog": "trunk_extension",
  "Remo invertido": "horizontal_pull",
  "Curl isométrico de bíceps": "elbow_flexion",
  "Flexión pica": "vertical_push",
  "Fondos en banco": "elbow_extension",
  "Elevación lateral tumbado": "shoulder_abduction",
  "Curl femoral deslizante": "knee_flexion",
  "Leg press": "squat",
  "Chest press machine": "horizontal_push",
  "Seated leg curl": "knee_flexion",
  "Leg extension": "knee_extension",
  "Pec deck": "horizontal_adduction",
  "Shoulder press machine": "vertical_push",
  "Seated row machine": "horizontal_pull",
  "Assisted pull-up machine": "vertical_pull",
  "Cable triceps pushdown": "elbow_extension",
  "Cable biceps curl": "elbow_flexion",
  "Cable face pull": "horizontal_pull",
  "Hip abduction machine": "hip_abduction",
  "Hip adduction machine": "hip_adduction",
  "Calf raise machine": "ankle_plantarflexion",
  "Back extension machine": "trunk_extension",
};

const DEMO_SPLIT_GROUPS: Record<string, Set<string>> = {
  push: new Set([
    "horizontal_push",
    "vertical_push",
    "horizontal_adduction",
    "elbow_extension",
    "shoulder_abduction",
  ]),
  pull: new Set(["horizontal_pull", "vertical_pull", "elbow_flexion"]),
  legs: new Set([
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
  ]),
  upper: new Set([
    "horizontal_push",
    "vertical_push",
    "horizontal_adduction",
    "horizontal_pull",
    "vertical_pull",
    "elbow_flexion",
    "elbow_extension",
    "shoulder_abduction",
  ]),
  lower: new Set([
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
  ]),
  chest: new Set(["horizontal_push", "horizontal_adduction"]),
  back: new Set(["horizontal_pull", "vertical_pull"]),
  shoulders: new Set(["vertical_push", "shoulder_abduction"]),
  arms: new Set(["elbow_flexion", "elbow_extension"]),
  "chest & back": new Set([
    "horizontal_push",
    "horizontal_adduction",
    "horizontal_pull",
    "vertical_pull",
  ]),
  "shoulders & arms": new Set([
    "vertical_push",
    "shoulder_abduction",
    "elbow_flexion",
    "elbow_extension",
  ]),
};

function demoExerciseMatchesSplit(exercise: Exercise, label: string) {
  if (label.toLowerCase() === "full body") return true;
  return (
    DEMO_SPLIT_GROUPS[label.toLowerCase()]?.has(exercise.modality || "") ??
    false
  );
}

export function resetDemo() {
  counter = 50;
  profile = {
    id: 1,
    user_id: 1,
    birth_date: "2000-01-01",
    gender: "male",
    height_cm: 175,
    weight_kg: 75,
    fitness_level: "beginner",
    goal: "general_fitness",
    secondary_goals: [],
    days_per_week: 3,
    session_minutes: 45,
    available_equipment: ["bodyweight"],
    preferred_discipline: "strength",
  };
  exercises = [
    "Sentadilla corporal",
    "Flexión inclinada",
    "Puente de glúteos",
    "Bird dog",
  ].map((name, i) => ({
    ...meta(i + 1, name),
    discipline: "strength",
    exercise_type: "movement",
    equipment: "bodyweight",
    difficulty: "beginner",
    modality: DEMO_MODALITIES[name] || null,
    instructions:
      "Realiza el movimiento de forma controlada y dentro de un rango cómodo.",
    muscle_groups: [],
  }));
  const gymMachineNames = [
    "Leg press",
    "Chest press machine",
    "Seated leg curl",
    "Leg extension",
    "Pec deck",
    "Shoulder press machine",
    "Seated row machine",
    "Assisted pull-up machine",
    "Cable triceps pushdown",
    "Cable biceps curl",
    "Cable face pull",
    "Hip abduction machine",
    "Hip adduction machine",
    "Calf raise machine",
    "Back extension machine",
  ];
  exercises.push(
    ...gymMachineNames.map((name, index) => ({
      ...meta(index + 5, name),
      discipline: "strength",
      exercise_type: "resistance",
      equipment: name.startsWith("Cable") ? "cable" : "machine",
      difficulty: "beginner",
      modality: DEMO_MODALITIES[name] || null,
      instructions:
        "Realiza el movimiento de forma controlada y dentro de un rango cómodo.",
      muscle_groups: [],
    })),
  );
  const bodyweightExtras = [
    "Remo invertido",
    "Curl isométrico de bíceps",
    "Flexión pica",
    "Fondos en banco",
    "Elevación lateral tumbado",
    "Curl femoral deslizante",
  ];
  exercises.push(
    ...bodyweightExtras.map((name, index) => ({
      ...meta(index + 20, name),
      discipline: "strength",
      exercise_type: "movement",
      equipment: "bodyweight",
      difficulty: "beginner",
      modality: DEMO_MODALITIES[name] || null,
      instructions:
        "Realiza el movimiento de forma controlada y dentro de un rango cómodo.",
      muscle_groups: [],
    })),
  );
  workouts = [
    {
      ...meta(1, "Full Body · Base"),
      discipline: "strength",
      exercises: exercises.slice(0, 4).map((e, i) => ({
        exercise_id: e.id,
        position: i + 1,
        sets: 2,
        reps: 8,
        rest_seconds: 90,
      })),
    },
  ];
  plans = [
    {
      ...meta(1, "Tu punto de partida"),
      owner_id: 1,
      source: "USER",
      visibility: "private",
      weeks: 4,
      goal: "general_fitness",
      split_id: null,
      schedule: Array.from({ length: 4 }, (_, i) =>
        [1, 3, 5].map((day) => ({
          week: i + 1,
          day,
          workout_id: 1,
          phase: "base",
        })),
      ).flat(),
    },
  ];
  const demoFood = (
    id: number,
    name: string,
    calories: number,
    protein_g: number,
    carbs_g: number,
    fat_g: number,
    serving_grams: number,
    category: string,
    preparation: string,
    aliases: string[],
  ): Food => ({
    id,
    name,
    name_es: name,
    category_es: category,
    calories,
    protein_g,
    carbs_g,
    fat_g,
    serving_grams,
    owner_id: null,
    source: "SYSTEM",
    reference: "Dato aproximado de demostración",
    category,
    preparation,
    region: null,
    data_quality: "estimated",
    nutrient_basis: "per_100g",
    energy_method: null,
    source_dataset: "LEGACY_DEMO",
    source_food_id: null,
    source_url: null,
    source_version: null,
    imported_at: null,
    aliases,
    fiber_g: null,
    sugars_g: null,
    saturated_fat_g: null,
    sodium_mg: null,
    cholesterol_mg: null,
    potassium_mg: null,
    calcium_mg: null,
    iron_mg: null,
  });
  foods = [
    demoFood(
      1,
      "Arroz blanco, cocido",
      130,
      2.7,
      28.2,
      0.3,
      150,
      "Cereales",
      "cocido",
      ["arroz"],
    ),
    demoFood(
      2,
      "Pechuga de pollo, cocida",
      165,
      31,
      0,
      3.6,
      100,
      "Carnes",
      "cocido",
      ["pollo"],
    ),
    demoFood(3, "Banana", 89, 1.1, 22.8, 0.3, 100, "Frutas", "crudo", [
      "guineo",
      "banano",
    ]),
  ];
  target = { calories: 2000, protein_g: 125, carbs_g: 225, fat_g: 66.7 };
  meals = [
    {
      id: 1,
      food_id: 1,
      food_name: foods[0]!.name_es || foods[0]!.name,
      recorded_on: today(),
      portion_id: null,
      portion_name: null,
      quantity: null,
      meal: "lunch",
      grams: 150,
      calories: 195,
      protein_g: 4.05,
      carbs_g: 42.3,
      fat_g: 0.45,
    },
    {
      id: 2,
      food_id: 2,
      food_name: foods[1]!.name_es || foods[1]!.name,
      recorded_on: today(),
      portion_id: null,
      portion_name: null,
      quantity: null,
      meal: "lunch",
      grams: 100,
      calories: 165,
      protein_g: 31,
      carbs_g: 0,
      fat_g: 3.6,
    },
  ];
  weights = [
    { id: 1, recorded_on: "2026-09-20", weight_kg: 76.2 },
    { id: 2, recorded_on: today(), weight_kg: 75 },
  ];
  logs = [];
}
resetDemo();
export async function demoRequest(
  rawPath: string,
  method: string,
  rawBody?: unknown,
): Promise<unknown> {
  await new Promise((resolve) => setTimeout(resolve, 120));
  const url = new URL(rawPath, "https://demo.kenfit.local");
  const path = url.pathname;
  const body = (rawBody || {}) as Record<string, any>;
  const id = Number(path.split("/")[2]);
  const page = (items: unknown[]) =>
    items.slice(
      Number(url.searchParams.get("offset") || 0),
      Number(url.searchParams.get("offset") || 0) +
        Number(url.searchParams.get("limit") || 100),
    );
  const find = <T extends { id: number }>(items: T[], key: number) => {
    const item = items.find((x) => x.id === key);
    if (!item) throw new Error("Contenido de demostración no encontrado.");
    return item;
  };
  if (path === "/auth/me") return demoUser;
  if (path === "/fitness-profile") {
    if (method === "POST" || method === "PATCH" || method === "PUT")
      profile = { ...profile, ...body };
    return profile;
  }
  if (path === "/exercises" && method === "GET")
    return page(exercises.filter((x) => x.is_active));
  if (path === "/exercises" && method === "POST") {
    const e = {
      ...meta(++counter, body.name),
      discipline: body.discipline,
      exercise_type: body.exercise_type,
      equipment: body.equipment ?? null,
      difficulty: null,
      instructions: body.instructions ?? null,
      modality: null,
      owner_id: 1,
      source: "USER",
      visibility: "private",
      muscle_groups: [],
    } as Exercise;
    exercises.push(e);
    return e;
  }
  if (path === "/workouts" && method === "GET")
    return page(workouts.filter((x) => x.is_active));
  if (path === "/workouts" && method === "POST") {
    const w = {
      ...meta(++counter, body.name),
      ...body,
      owner_id: 1,
      source: "USER",
      visibility: "private",
    } as Workout;
    workouts.push(w);
    return w;
  }
  if (path.startsWith("/workouts/")) {
    const w = find(workouts, id);
    if (method === "PUT") {
      if (w.source === "SYSTEM")
        throw new Error("Duplica la sesión oficial antes de editarla.");
      Object.assign(w, body);
      return w;
    }
    if (path.endsWith("/duplicate")) {
      const copy = {
        ...w,
        id: ++counter,
        name: w.name + " · Mi copia",
        owner_id: 1,
        source: "USER",
        visibility: "private",
        parent_id: w.id,
        exercises: w.exercises.map((x) => ({ ...x })),
      };
      workouts.push(copy);
      return copy;
    }
    return w;
  }
  if (path === "/training-plans") return page(plans);
  if (path.startsWith("/training-plans/")) return find(plans, id);
  if (path === "/splits") return [];
  if (path === "/recommendations/training-plan") {
    const weeks = Number(body.weeks || 4),
      days = Number(body.days_per_week || profile.days_per_week),
      level = profile.fitness_level.toLowerCase(),
      experienced = [
        "intermediate",
        "intermedio",
        "advanced",
        "avanzado",
        "expert",
        "experto",
      ].includes(level);
    if (!["strength", "hypertrophy"].includes(profile.preferred_discipline))
      throw new Error(
        "La demostración incluye una plantilla de fuerza. Las demás disciplinas se generan con una cuenta conectada al backend.",
      );
    if (days > 4 && !experienced)
      throw new Error(
        "Con nivel principiante, empieza con un máximo de cuatro sesiones de fuerza.",
      );
    let splitType = String(body.split_type || "auto");
    if (splitType === "auto") {
      const advanced = ["advanced", "avanzado", "expert", "experto"].includes(
        level,
      );
      const hypertrophyGoal = [
        "muscle_gain",
        "hypertrophy",
        "ganancia_muscular",
        "hipertrofia",
      ].includes(profile.goal);

      if (days <= 3) {
        splitType = "full_body";
      } else if (days === 4) {
        splitType = "upper_lower";
      } else if (days === 5) {
        splitType = advanced && hypertrophyGoal ? "bro_split" : "upper_lower";
      } else {
        splitType = advanced && hypertrophyGoal ? "arnold" : "ppl";
      }
    }
    const allowed: Record<string, number[]> = {
      full_body: [1, 2, 3],
      upper_lower: [4, 5],
      ppl: [3, 6],
      arnold: [6],
      bro_split: [5],
    };
    if (!allowed[splitType] || !allowed[splitType]!.includes(days))
      throw new Error(
        "La distribución elegida no es compatible con tus días de entrenamiento.",
      );
    if (["arnold", "bro_split"].includes(splitType) && !experienced)
      throw new Error(
        "Arnold y Bro Split requieren experiencia intermedia o avanzada.",
      );
    if (splitType === "ppl" && days === 6 && !experienced)
      throw new Error(
        "PPL de seis días requiere experiencia intermedia o avanzada.",
      );
    const labelsBySplit: Record<string, string[]> = {
      full_body: Array(days).fill("Full Body"),
      upper_lower:
        days === 5
          ? ["Upper", "Lower", "Upper", "Lower", "Full Body"]
          : ["Upper", "Lower", "Upper", "Lower"],
      ppl:
        days === 3
          ? ["Push", "Pull", "Legs"]
          : ["Push", "Pull", "Legs", "Push", "Pull", "Legs"],
      arnold: [
        "Chest & Back",
        "Shoulders & Arms",
        "Legs",
        "Chest & Back",
        "Shoulders & Arms",
        "Legs",
      ],
      bro_split: ["Chest", "Back", "Shoulders", "Legs", "Arms"],
    };
    const patternByDays: Record<number, number[]> = {
      1: [1],
      2: [1, 4],
      3: [1, 3, 5],
      4: [1, 2, 4, 6],
      5: [1, 2, 3, 5, 6],
      6: [1, 2, 3, 4, 5, 6],
    };
    const labels = labelsBySplit[splitType]!;
    const gymOnly = profile.available_equipment.includes("gym_only");
    const pool = exercises.filter((exercise) =>
      gymOnly
        ? [
            "machine",
            "cable",
            "dumbbell",
            "barbell",
            "kettlebell",
            "resistance_band",
          ].includes(exercise.equipment || "")
        : exercise.equipment === "bodyweight",
    );
    if (!pool.length)
      throw new Error(
        "No hay ejercicios disponibles para el equipo seleccionado.",
      );
    const dayWorkoutIds = labels.map((label, dayIndex) => {
      const matching = pool.filter((exercise) =>
        demoExerciseMatchesSplit(exercise, label),
      );
      if (!matching.length)
        throw new Error(
          `El catálogo de demostración no tiene ejercicios para el patrón ${label}. Prueba con otra distribución o conecta tu cuenta.`,
        );
      const offset = dayIndex % matching.length;
      const rotated = matching.slice(offset).concat(matching.slice(0, offset));
      const workout: Workout = {
        ...meta(
          ++counter,
          gymOnly && dayIndex === 0
            ? "Fuerza · Solo gimnasio"
            : `${label} · Sesión`,
        ),
        owner_id: 1,
        source: "USER",
        visibility: "private",
        discipline: profile.preferred_discipline,
        exercises: rotated
          .slice(0, Math.min(5, rotated.length))
          .map((exercise, index) => ({
            exercise_id: exercise.id,
            position: index + 1,
            sets: 2,
            reps: 10,
            rest_seconds: 90,
          })),
      };
      workouts.push(workout);
      return workout.id;
    });
    const p = {
      ...meta(++counter, `Plan inicial · ${splitType.replace("_", " ")}`),
      source: "USER",
      owner_id: 1,
      visibility: "private",
      weeks,
      goal: profile.goal,
      split_id: null,
      schedule: Array.from({ length: weeks }, (_, i) =>
        Array.from({ length: days }, (_, d) => ({
          week: i + 1,
          day: patternByDays[days]![d]!,
          workout_id: dayWorkoutIds[d]!,
          phase: "base",
        })),
      ).flat(),
    };
    plans.push(p);
    return p;
  }
  if (path === "/workout-logs" && method === "POST") {
    const input = body as LogInput;
    const w = find(workouts, input.workout_id);
    const results = input.results.map((result: SetInput) => {
      const item = w.exercises.find((x) => x.position === result.position)!;
      return {
        ...result,
        exercise_id: item.exercise_id,
        exercise_name: find(exercises, item.exercise_id).name,
        prescribed_sets: item.sets ?? null,
        prescribed_reps: item.reps ?? null,
        prescribed_weight_kg: item.weight_kg ?? null,
        prescribed_duration_seconds: item.duration_seconds ?? null,
        prescribed_distance_meters: item.distance_meters ?? null,
      };
    });
    const log = { ...input, id: ++counter, workout_name: w.name, results };
    logs.unshift(log);
    return log;
  }
  if (path === "/workout-logs") return page(logs);
  if (path.startsWith("/workout-logs/")) return find(logs, id);
  if (path === "/recommendations/progression")
    return {
      log_id: body.log_id,
      suggestions: [
        {
          position: 1,
          action: "repeat_and_review",
          suggested_weight_kg: null,
          notice: "Repite y revisa la técnica; esta es una demostración.",
        },
      ],
    };
  if (path === "/progress/weight") {
    if (method === "PUT") {
      const existing = weights.find((w) => w.recorded_on === body.recorded_on);
      if (existing) existing.weight_kg = body.weight_kg;
      else
        weights.push({
          id: ++counter,
          recorded_on: body.recorded_on,
          weight_kg: body.weight_kg,
        });
      return weights.find((w) => w.recorded_on === body.recorded_on);
    }
    return page(
      [...weights].sort((a, b) => b.recorded_on.localeCompare(a.recorded_on)),
    );
  }
  if (path === "/progress/summary") {
    const sorted = [...weights].sort((a, b) =>
      a.recorded_on.localeCompare(b.recorded_on),
    );
    return {
      workouts_completed: logs.filter((x) => x.status === "completed").length,
      workouts_partial: logs.filter((x) => x.status === "partial").length,
      workouts_skipped: logs.filter((x) => x.status === "skipped").length,
      total_duration_seconds: logs.reduce(
        (sum, x) => sum + (x.duration_seconds || 0),
        0,
      ),
      latest_weight_kg: sorted.at(-1)?.weight_kg ?? null,
      weight_change_kg:
        sorted.length > 1
          ? sorted.at(-1)!.weight_kg - sorted[0]!.weight_kg
          : null,
    };
  }
  const portionPath = path.match(/^\/nutrition\/foods\/(\d+)\/portions$/);
  if (portionPath && method === "GET") {
    const food = find(foods, Number(portionPath[1]));
    const portion: FoodPortion[] = food.serving_grams
      ? [
          {
            id: food.id * 1000 + 1,
            food_id: food.id,
            name: "Standard serving",
            name_es: "Porción estándar",
            grams: food.serving_grams,
            is_default: true,
          },
        ]
      : [];
    return portion;
  }
  if (path === "/nutrition/foods") {
    if (method === "POST") {
      const food = {
        ...body,
        id: ++counter,
        source: "USER",
        owner_id: 1,
        name_es: body.name_es ?? body.name,
        category_es: body.category_es ?? body.category ?? null,
        category: body.category ?? null,
        preparation: body.preparation ?? null,
        region: body.region ?? null,
        data_quality: "user_provided",
        nutrient_basis: "per_100g",
        energy_method: null,
        source_dataset: "USER_ENTRY",
        source_food_id: null,
        source_url: null,
        source_version: null,
        imported_at: null,
        aliases: body.aliases ?? null,
        fiber_g: body.fiber_g ?? null,
        sugars_g: body.sugars_g ?? null,
        saturated_fat_g: body.saturated_fat_g ?? null,
        sodium_mg: body.sodium_mg ?? null,
        cholesterol_mg: body.cholesterol_mg ?? null,
        potassium_mg: body.potassium_mg ?? null,
        calcium_mg: body.calcium_mg ?? null,
        iron_mg: body.iron_mg ?? null,
      } as unknown as Food;
      foods.push(food);
      return food;
    }
    const search = url.searchParams.get("search")?.toLowerCase() || "";
    return page(
      foods.filter(
        (f) =>
          f.name.toLowerCase().includes(search) ||
          (f.name_es || "").toLowerCase().includes(search) ||
          (f.aliases || []).some((alias) =>
            alias.toLowerCase().includes(search),
          ),
      ),
    );
  }
  if (path === "/nutrition/targets") {
    if (method === "PUT") target = body as Macros;
    return target;
  }
  if (path === "/nutrition/estimate")
    return {
      ...target,
      resting_energy_estimate: 1650,
      method: "Vista de demostración",
      notice:
        "Valores de ejemplo. No se ha calculado una recomendación para tu cuerpo.",
    };
  if (path === "/nutrition/meals" && method === "POST") {
    const food = find(foods, body.food_id);
    const portion = body.portion_id
      ? food.serving_grams
        ? {
            id: food.id * 1000 + 1,
            name: "Porción estándar",
            grams: food.serving_grams,
          }
        : null
      : null;
    if (body.portion_id && (!portion || portion.id !== body.portion_id))
      throw new Error("Porción no encontrada para este alimento.");
    const grams =
      body.grams ??
      (body.servings !== undefined
        ? body.servings * (food.serving_grams ?? 100)
        : body.quantity * (portion?.grams ?? 0));
    const meal = {
      id: ++counter,
      food_id: food.id,
      food_name: food.name_es || food.name,
      portion_id: portion?.id ?? null,
      portion_name:
        portion?.name ??
        (body.servings !== undefined ? "Porción estándar" : null),
      quantity: body.quantity ?? body.servings ?? null,
      recorded_on: body.recorded_on,
      meal: body.meal,
      grams,
      calories: (food.calories! * grams) / 100,
      protein_g: (food.protein_g! * grams) / 100,
      carbs_g: (food.carbs_g! * grams) / 100,
      fat_g: (food.fat_g! * grams) / 100,
      fiber_g: food.fiber_g === null ? null : (food.fiber_g * grams) / 100,
      sugars_g: food.sugars_g === null ? null : (food.sugars_g * grams) / 100,
      saturated_fat_g:
        food.saturated_fat_g === null
          ? null
          : (food.saturated_fat_g * grams) / 100,
      sodium_mg:
        food.sodium_mg === null ? null : (food.sodium_mg * grams) / 100,
      cholesterol_mg:
        food.cholesterol_mg === null
          ? null
          : (food.cholesterol_mg * grams) / 100,
      potassium_mg:
        food.potassium_mg === null ? null : (food.potassium_mg * grams) / 100,
      calcium_mg:
        food.calcium_mg === null ? null : (food.calcium_mg * grams) / 100,
      iron_mg: food.iron_mg === null ? null : (food.iron_mg * grams) / 100,
    };
    meals.push(meal);
    return meal;
  }
  if (path.startsWith("/nutrition/meals/") && method === "DELETE") {
    const mealId = Number(path.split("/")[3]);
    meals = meals.filter((x) => x.id !== mealId);
    return undefined;
  }
  if (path === "/nutrition/summary") {
    const day = url.searchParams.get("recorded_on") || today();
    const entries = meals.filter((x) => x.recorded_on === day);
    const consumed: Macros & FoodNutrients = {
      calories: 0,
      protein_g: 0,
      carbs_g: 0,
      fat_g: 0,
      fiber_g: null,
      sugars_g: null,
      saturated_fat_g: null,
      sodium_mg: null,
      cholesterol_mg: null,
      potassium_mg: null,
      calcium_mg: null,
      iron_mg: null,
    };
    for (const e of entries) {
      for (const k of ["calories", "protein_g", "carbs_g", "fat_g"] as const) {
        consumed[k] += e[k];
      }
    }
    for (const k of [
      "fiber_g",
      "sugars_g",
      "saturated_fat_g",
      "sodium_mg",
      "cholesterol_mg",
      "potassium_mg",
      "calcium_mg",
      "iron_mg",
    ] as const) {
      const values = entries.map((entry) => entry[k]);
      consumed[k] =
        values.length === 0
          ? 0
          : values.every((value) => value !== null && value !== undefined)
            ? values.reduce((sum, value) => sum + (value ?? 0), 0)
            : null;
    }
    const remaining: Macros = {
      calories: target.calories - consumed.calories,
      protein_g: target.protein_g - consumed.protein_g,
      carbs_g: target.carbs_g - consumed.carbs_g,
      fat_g: target.fat_g - consumed.fat_g,
    };
    return { recorded_on: day, entries, consumed, target, remaining };
  }
  throw new Error(
    `Esta función todavía no está disponible en la demostración: ${path}`,
  );
}
