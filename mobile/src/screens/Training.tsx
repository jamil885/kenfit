import { useState } from "react";
import { Text } from "react-native";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigation } from "@react-navigation/native";
import type { NativeStackNavigationProp } from "@react-navigation/native-stack";
import {
  Screen,
  Heading,
  Card,
  Button,
  Chips,
  ErrorBox,
  Loading,
  Section,
  Row,
  Empty,
  Notice,
  styles,
} from "../components/ui";
import { allPages, request } from "../lib/api";
import { useSession } from "../state/Session";
import { disciplineLabels, message } from "../lib/utils";
import type {
  RootStackParams,
  Plan,
  Workout,
  Split,
  FemaleAthleteGuidance,
  LifeStage,
  LifeStageGuidance,
} from "../types";
type SplitChoice =
  "auto" | "full_body" | "upper_lower" | "ppl" | "arnold" | "bro_split";

export function TrainingScreen() {
  const nav = useNavigation<NativeStackNavigationProp<RootStackParams>>(),
    cache = useQueryClient();
  const { profile } = useSession();
  const [splitChoice, setSplitChoice] = useState<SplitChoice>("auto");
  const strengthDiscipline = ["strength", "hypertrophy"].includes(
    profile?.preferred_discipline || "",
  );
  const trainingDays = profile?.days_per_week || 3;
  const level = (profile?.fitness_level || "beginner").toLowerCase();
  const experienced = [
    "intermediate",
    "intermedio",
    "advanced",
    "avanzado",
    "expert",
    "experto",
  ].includes(level);
  const upperLowerAvailable =
    trainingDays === 4 || (trainingDays === 5 && experienced);
  const splitChoices: { value: SplitChoice; label: string }[] = [
    { value: "auto", label: "Automático" },
    ...(trainingDays <= 3
      ? [{ value: "full_body" as const, label: "Full Body" }]
      : []),
    ...(upperLowerAvailable
      ? [{ value: "upper_lower" as const, label: "Upper/Lower" }]
      : []),
    ...([3, 6].includes(trainingDays) && experienced
      ? [{ value: "ppl" as const, label: "PPL" }]
      : []),
    ...(trainingDays === 6 && experienced
      ? [{ value: "arnold" as const, label: "Arnold" }]
      : []),
    ...(trainingDays === 5 && experienced
      ? [{ value: "bro_split" as const, label: "Bro Split" }]
      : []),
  ];
  const selectedSplit: SplitChoice = splitChoices.some(
    (option) => option.value === splitChoice,
  )
    ? splitChoice
    : "auto";
  const isFemaleProfile = ["female", "femenino", "mujer", "woman"].includes(
    profile?.gender?.trim().toLowerCase() || "",
  );
  const [lifeStage, setLifeStage] = useState<LifeStage | null>(null);
  const femaleGuidance = useQuery({
    queryKey: ["female-athlete-guidance", profile?.preferred_discipline],
    queryFn: ({ signal }) =>
      request<FemaleAthleteGuidance>("/recommendations/female-athlete", {
        signal,
      }),
    enabled: isFemaleProfile,
  });
  const lifeStageGuidance = useQuery({
    queryKey: ["life-stage-guidance", lifeStage],
    queryFn: ({ signal }) =>
      request<LifeStageGuidance>(
        `/recommendations/life-stage?stage=${lifeStage}`,
        { signal },
      ),
    enabled: isFemaleProfile && lifeStage !== null,
  });
  const plans = useQuery({
    queryKey: ["plans"],
    queryFn: ({ signal }) => allPages<Plan>("/training-plans", signal),
  });
  const workouts = useQuery({
    queryKey: ["workouts"],
    queryFn: ({ signal }) => allPages<Workout>("/workouts", signal),
  });
  const splits = useQuery({
    queryKey: ["splits"],
    queryFn: ({ signal }) => allPages<Split>("/splits", signal),
  });
  const [busy, setBusy] = useState(false),
    [error, setError] = useState<string | null>(null);
  const generate = async () => {
    setBusy(true);
    setError(null);
    try {
      const plan = await request<Plan>("/recommendations/training-plan", {
        method: "POST",
        body: {
          weeks: 4,
          split_type: strengthDiscipline ? selectedSplit : "auto",
        },
      });
      await cache.invalidateQueries({ queryKey: ["plans"] });
      await cache.invalidateQueries({ queryKey: ["workouts"] });
      await cache.invalidateQueries({ queryKey: ["splits"] });
      nav.navigate("Plan", { planId: plan.id });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const secondaryGoalExplanation = () => {
    const goals = profile?.secondary_goals || [];
    const messages: string[] = [];
    if (goals.includes("strength")) {
      messages.push(
        "Fuerza secundaria: prioriza series de 6 repeticiones en movimientos compuestos.",
      );
    }
    if (goals.includes("muscle_gain")) {
      messages.push(
        "Hipertrofia secundaria: añade volumen accesorio moderado, con un límite de cuatro series.",
      );
    }
    if (goals.includes("endurance") || goals.includes("fat_loss")) {
      messages.push(
        "Resistencia o pérdida de grasa: añade un bloque aeróbico suave de 5 a 10 minutos.",
      );
    }
    if (messages.length === 0) {
      return "El objetivo principal dirige la prescripción. Los objetivos secundarios que aún no tienen un ajuste específico se guardan, pero no cambian automáticamente el entrenamiento ni los macros.";
    }
    return messages.join(" ");
  };

  const splitExplanation = () => {
    const discipline = profile?.preferred_discipline || "";
    if (selectedSplit !== "auto") {
      const descriptions: Record<Exclude<SplitChoice, "auto">, string> = {
        full_body:
          "Full Body: cada sesión trabaja varios patrones y grupos musculares. Es la opción más práctica con una frecuencia de uno a tres días.",
        upper_lower:
          trainingDays === 5
            ? "Upper/Lower + Full Body: alterna tren superior e inferior y añade una quinta sesión global con volumen controlado."
            : "Upper/Lower: alterna sesiones de tren superior e inferior para distribuir el volumen semanal.",
        ppl:
          trainingDays === 3
            ? "PPL: organiza tus tres sesiones en empuje, tracción y piernas. Cada bloque aparece una vez por semana."
            : "PPL: seis sesiones en ciclo de empuje, tracción y piernas. Requiere experiencia y recuperación suficientes.",
        arnold:
          "Arnold Split: pecho/espalda, hombros/brazos y piernas, repetidos dos veces por semana. Se limita a perfiles con experiencia.",
        bro_split:
          "Bro Split: cinco sesiones con un énfasis muscular distinto por día. Requiere experiencia y control del volumen.",
      };
      return descriptions[selectedSplit];
    }
    if (discipline === "strength" || discipline === "hypertrophy") {
      const days = Number(profile?.days_per_week || 3);
      const level = (profile?.fitness_level || "beginner").toLowerCase();
      const advanced = ["advanced", "avanzado", "expert", "experto"].includes(
        level,
      );
      const intermediate = ["intermediate", "intermedio"].includes(level);
      const hypertrophyGoal = [
        "muscle_gain",
        "hypertrophy",
        "ganancia_muscular",
      ].includes(profile?.goal || "");
      if (days <= 3) {
        return "Full Body: opción predeterminada para 1–3 días. Cada sesión trabaja varios patrones y grupos musculares; es una distribución práctica cuando la frecuencia semanal es baja.";
      }
      if (days === 4) {
        return "Upper/Lower: cuatro días alternando tren superior y tren inferior. La selección y el volumen se ajustan según tu nivel, objetivo, equipo y duración disponible.";
      }
      if (days > 4 && !advanced && !intermediate) {
        return "Con nivel principiante, KenFit limita la generación automática de fuerza a cuatro días por semana. Reduce la frecuencia para priorizar técnica y recuperación.";
      }
      if (days === 5) {
        return advanced && hypertrophyGoal
          ? "Bro Split: cinco sesiones con énfasis muscular distinto por día. Solo se propone a perfiles intermedios/avanzados con objetivo de hipertrofia."
          : "Upper/Lower + Full Body: cuatro sesiones divididas entre tren superior e inferior y una quinta sesión global, evitando imponer un Bro Split a quien aún no tiene experiencia avanzada.";
      }
      return advanced && hypertrophyGoal
        ? "Arnold Split: seis sesiones organizadas en pecho/espalda, hombros/brazos y piernas, repetidas dos veces. Se reserva para perfiles avanzados con objetivo de hipertrofia."
        : "Push/Pull/Legs: seis sesiones en ciclo de empuje, tracción y piernas. La frecuencia alta requiere experiencia y recuperación adecuadas; si eres principiante, reduce días y prioriza Full Body.";
    }
    return "La estructura se adapta a la disciplina elegida, la frecuencia semanal y la duración de sesión. Running, ciclismo, calistenia, halterofilia, movilidad y entrenamiento híbrido usan distribuciones propias, no splits clásicos de musculación.";
  };

  return (
    <Screen
      onRefresh={() => {
        void plans.refetch();
        void workouts.refetch();
        void splits.refetch();
      }}
      refreshing={
        plans.isRefetching || workouts.isRefetching || splits.isRefetching
      }
    >
      <Heading
        eyebrow="ENTRENAMIENTO"
        title="Muévete con intención"
        subtitle="Tu estructura, tus sesiones y espacio para crear algo propio."
      />
      <Card>
        <Text style={styles.eyebrow}>TU PUNTO DE PARTIDA</Text>
        <Text style={styles.cardTitle}>Un plan para empezar</Text>
        <Text style={styles.body}>
          {disciplineLabels[profile?.preferred_discipline || ""] ||
            profile?.preferred_discipline}{" "}
          · {profile?.days_per_week} días por semana ·{" "}
          {profile?.session_minutes} minutos disponibles
        </Text>
        {strengthDiscipline && (
          <Chips
            label="Distribución de entrenamiento"
            value={selectedSplit}
            onChange={setSplitChoice}
            values={splitChoices}
          />
        )}
        <Notice>
          Generaremos una plantilla de 4 semanas. Revísala antes de entrenar; no
          reemplaza una evaluación profesional. Puedes dejar la distribución en
          automático o elegir una compatible con tus días y experiencia.
        </Notice>
        <ErrorBox error={error} />
        <Button
          title="Generar mi plan inicial"
          loading={busy}
          onPress={() => void generate()}
        />
      </Card>
      <Card>
        <Text style={styles.cardTitle}>¿Cómo se estructura tu plan?</Text>
        <Text style={styles.body}>{splitExplanation()}</Text>
        {strengthDiscipline && selectedSplit !== "auto" && (
          <Text style={styles.caption}>
            Selección manual:{" "}
            {
              splitChoices.find((option) => option.value === selectedSplit)
                ?.label
            }
            . El generador validará que sea compatible con tu perfil.
          </Text>
        )}
        <Text style={styles.caption}>{secondaryGoalExplanation()}</Text>
        <Notice>
          En automático, KenFit selecciona la distribución por frecuencia,
          experiencia y objetivo. Si eliges un split manual, se valida contra
          tus días disponibles y nivel de experiencia.
        </Notice>
      </Card>
      <Card>
        <Text style={styles.cardTitle}>
          Motor de entrenamiento multideportivo
        </Text>
        <Text style={styles.body}>
          Consulta periodización por disciplina, análisis de carga muscular,
          métricas de rendimiento y sesiones en curso.
        </Text>
        <Button
          title="Abrir entrenamiento avanzado"
          secondary
          onPress={() => nav.navigate("AdvancedTraining")}
        />
      </Card>
      {isFemaleProfile && (
        <>
          <Card>
            <Text style={styles.cardTitle}>KenFit Cycle</Text>
            <Text style={styles.body}>
              Seguimiento opcional del ciclo, bienestar diario y recomendaciones
              ajustadas a tus registros.
            </Text>
            <Button
              title="Entrar a KenFit Cycle"
              onPress={() => nav.navigate("Cycle")}
            />
          </Card>
          <Section title="Entrenamiento femenino basado en evidencia" />
          {femaleGuidance.isPending ? (
            <Loading />
          ) : femaleGuidance.error ? (
            <ErrorBox
              error={message(femaleGuidance.error)}
              retry={() => void femaleGuidance.refetch()}
            />
          ) : femaleGuidance.data ? (
            <Card>
              <Text style={styles.cardTitle}>{femaleGuidance.data.title}</Text>
              <Text style={styles.body}>
                {femaleGuidance.data.discipline_focus}
              </Text>
              <Text style={styles.eyebrow}>PROGRAMACIÓN</Text>
              {femaleGuidance.data.programming.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>CICLO Y HORMONAS</Text>
              {femaleGuidance.data.cycle_and_hormones.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>NUTRICIÓN Y SALUD</Text>
              {femaleGuidance.data.fueling_and_health.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>PREVENCIÓN DE LESIONES</Text>
              {femaleGuidance.data.injury_prevention.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>ETAPAS DE VIDA</Text>
              {femaleGuidance.data.life_stages.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Notice>{femaleGuidance.data.generator_support.notice}</Notice>
              <Notice>{femaleGuidance.data.notice}</Notice>
            </Card>
          ) : null}
        </>
      )}
      {isFemaleProfile && (
        <Card>
          <Text style={styles.cardTitle}>Programación por etapa de vida</Text>
          <Text style={styles.body}>
            Selecciona una etapa para consultar recomendaciones educativas.
            KenFit no da autorización médica ni genera automáticamente un plan
            clínico.
          </Text>
          {(
            [
              ["pregnancy", "Embarazo"],
              ["postpartum", "Posparto"],
              ["perimenopause", "Perimenopausia"],
              ["menopause", "Menopausia"],
            ] as [LifeStage, string][]
          ).map(([stage, label]) => (
            <Row
              key={stage}
              title={label}
              subtitle={
                lifeStage === stage
                  ? "Etapa seleccionada"
                  : "Ver recomendaciones"
              }
              onPress={() => setLifeStage(stage)}
            />
          ))}
          {lifeStageGuidance.isPending && lifeStage !== null ? (
            <Loading />
          ) : lifeStageGuidance.error ? (
            <ErrorBox
              error={message(lifeStageGuidance.error)}
              retry={() => void lifeStageGuidance.refetch()}
            />
          ) : lifeStageGuidance.data ? (
            <>
              <Text style={styles.eyebrow}>{lifeStageGuidance.data.title}</Text>
              {lifeStageGuidance.data.principles.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Notice>{lifeStageGuidance.data.safety_boundary}</Notice>
            </>
          ) : null}
        </Card>
      )}
      <Card>
        <Text style={styles.cardTitle}>Tu biblioteca de entrenamiento</Text>
        <Text style={styles.body}>
          Administra tus splits y planes: crea, edita, duplica o archiva tus
          estructuras.
        </Text>
        <Button
          title="Gestionar splits y planes"
          secondary
          onPress={() => nav.navigate("ContentManager")}
        />
      </Card>
      <Card>
        <Text style={styles.cardTitle}>Catálogo de ejercicios</Text>
        <Text style={styles.body}>
          Administra tus ejercicios propios y duplica movimientos del catálogo a
          tu biblioteca.
        </Text>
        <Button
          title="Abrir biblioteca de ejercicios"
          secondary
          onPress={() => nav.navigate("ExerciseLibrary")}
        />
      </Card>
      <Section title="Planes de entrenamiento" />
      {plans.isPending ? (
        <Loading />
      ) : plans.error ? (
        <ErrorBox
          error={message(plans.error)}
          retry={() => void plans.refetch()}
        />
      ) : plans.data.length ? (
        <Card>
          {[...plans.data]
            .sort((a, b) => b.id - a.id)
            .map((p) => (
              <Row
                key={p.id}
                title={p.name}
                subtitle={`${p.weeks} semanas · ${p.source === "SYSTEM" ? "KenFit" : "Tu contenido"}`}
                onPress={() => nav.navigate("Plan", { planId: p.id })}
              />
            ))}
        </Card>
      ) : (
        <Empty
          title="Empieza con una estructura"
          description="Genera tu primer plan y úsalo como guía."
        />
      )}
      <Section
        title="Tus sesiones"
        action="Crear"
        onAction={() => nav.navigate("CreateWorkout")}
      />
      {workouts.isPending ? (
        <Loading />
      ) : workouts.error ? (
        <ErrorBox
          error={message(workouts.error)}
          retry={() => void workouts.refetch()}
        />
      ) : workouts.data.length ? (
        <Card>
          {workouts.data.map((w) => (
            <Row
              key={w.id}
              title={w.name}
              subtitle={`${disciplineLabels[w.discipline] || w.discipline} · ${w.exercises.length} ejercicios`}
              onPress={() => nav.navigate("Workout", { workoutId: w.id })}
            />
          ))}
        </Card>
      ) : (
        <Empty
          title="Sesiones a tu manera"
          description="Crea tu primera sesión con ejercicios del catálogo."
        />
      )}
      <Section title="Distribución de sesiones" />
      {splits.error ? (
        <ErrorBox
          error={message(splits.error)}
          retry={() => void splits.refetch()}
        />
      ) : (
        splits.data?.map((split) => (
          <Card key={split.id}>
            <Text style={styles.cardTitle}>{split.name}</Text>
            <Text style={styles.caption}>Ciclo de {split.cycle_days} días</Text>
            {split.days.map((day) => (
              <Row
                key={day.day}
                title={`Día ${day.day} · ${day.label || (day.workout_id ? "Entrenamiento" : "Descanso")}`}
                subtitle={
                  day.workout_id
                    ? workouts.data?.find((w) => w.id === day.workout_id)?.name
                    : undefined
                }
                onPress={
                  day.workout_id
                    ? () =>
                        nav.navigate("Workout", { workoutId: day.workout_id! })
                    : undefined
                }
              />
            ))}
          </Card>
        ))
      )}
    </Screen>
  );
}
