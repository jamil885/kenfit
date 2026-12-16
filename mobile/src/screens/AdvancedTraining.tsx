import { useState } from "react";
import { Text, View } from "react-native";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Screen,
  Heading,
  Card,
  Button,
  Chips,
  ErrorBox,
  Loading,
  Notice,
  Row,
  Section,
  styles,
} from "../components/ui";
import { allPages, request } from "../lib/api";
import { useSession } from "../state/Session";
import { disciplineLabels, message, format } from "../lib/utils";
import type { Workout } from "../types";

type Discipline =
  | "cycling"
  | "calisthenics"
  | "weightlifting"
  | "power"
  | "conditioning"
  | "hybrid";
type Blueprint = {
  discipline: string;
  weeks: {
    week: number;
    phase: string;
    set_multiplier: number;
    effort_rpe: number;
    progression_note: string;
  }[];
  weekly_schedule: {
    week: number;
    phase: string;
    effort_rpe: number;
    progression_note: string;
    sessions: Record<string, unknown>[];
  }[];
  sessions: Record<string, unknown>[];
  catalogue_codes: string[];
};
type VolumeHistory = {
  period_start: string;
  period_end: string;
  volume: Record<string, number>;
  notice: string;
};
type PerformanceHistory = {
  sessions: number;
  weekly_load: number;
  trend: string;
  records: Record<string, unknown>[];
};
type Taxonomy = {
  exercises: {
    code: string;
    discipline: string;
    movement_pattern: string;
    primary_muscles: string[];
    secondary_muscles: string[];
  }[];
  discipline_catalogue: Record<string, string[]>;
  volume_method: Record<string, number>;
};
type TrainingSession = {
  id: number;
  workout_id: number | null;
  training_plan_id: number | null;
  started_at: string;
  finished_at: string | null;
  status: string;
  notes: string | null;
};

const disciplines: { value: Discipline; label: string }[] = [
  { value: "cycling", label: "Ciclismo" },
  { value: "calisthenics", label: "Calistenia" },
  { value: "weightlifting", label: "Halterofilia" },
  { value: "power", label: "Potencia" },
  { value: "conditioning", label: "Acondicionamiento" },
  { value: "hybrid", label: "Híbrido" },
];
const levels = [
  { value: "beginner", label: "Principiante" },
  { value: "intermediate", label: "Intermedio" },
  { value: "advanced", label: "Avanzado" },
];

export function AdvancedTrainingScreen() {
  const { profile } = useSession();
  const cache = useQueryClient();
  const [discipline, setDiscipline] = useState<Discipline>(
    [
      "cycling",
      "calisthenics",
      "weightlifting",
      "power",
      "conditioning",
      "hybrid",
    ].includes(profile?.preferred_discipline || "")
      ? (profile!.preferred_discipline as Discipline)
      : "cycling",
  );
  const [level, setLevel] = useState(profile?.fitness_level || "beginner");
  const [weeks, setWeeks] = useState("4");
  const [blueprint, setBlueprint] = useState<Blueprint | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const workouts = useQuery({
    queryKey: ["workouts"],
    queryFn: ({ signal }) => allPages<Workout>("/workouts", signal),
  });
  const sessions = useQuery({
    queryKey: ["training-sessions"],
    queryFn: ({ signal }) =>
      request<TrainingSession[]>("/training-sessions", { signal }),
  });
  const volume = useQuery({
    queryKey: ["advanced-weekly-volume"],
    queryFn: ({ signal }) =>
      request<VolumeHistory>("/recommendations/weekly-volume/history", {
        signal,
      }),
  });
  const performance = useQuery({
    queryKey: ["advanced-performance-history"],
    queryFn: ({ signal }) =>
      request<PerformanceHistory>(
        "/recommendations/performance-summary/history",
        { signal },
      ),
  });
  const taxonomy = useQuery({
    queryKey: ["exercise-taxonomy"],
    queryFn: ({ signal }) =>
      request<Taxonomy>("/recommendations/exercise-taxonomy", { signal }),
  });

  const generate = async () => {
    setBusy(true);
    setError(null);
    setBlueprint(null);
    try {
      const result = await request<Blueprint>(
        "/recommendations/training-blueprint",
        {
          method: "POST",
          body: { discipline, fitness_level: level, weeks: Number(weeks) },
        },
      );
      setBlueprint(result);
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const startSession = async (workoutId: number) => {
    setBusy(true);
    setError(null);
    try {
      await request("/training-sessions", {
        method: "POST",
        body: { workout_id: workoutId },
      });
      await cache.invalidateQueries({ queryKey: ["training-sessions"] });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const finishSession = async (id: number, action: "complete" | "cancel") => {
    setBusy(true);
    setError(null);
    try {
      await request(`/training-sessions/${id}/${action}`, { method: "POST" });
      await cache.invalidateQueries({ queryKey: ["training-sessions"] });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const refresh = () => {
    void sessions.refetch();
    void volume.refetch();
    void performance.refetch();
    void taxonomy.refetch();
  };

  return (
    <Screen
      onRefresh={refresh}
      refreshing={
        sessions.isRefetching || volume.isRefetching || performance.isRefetching
      }
    >
      <Heading
        eyebrow="MOTOR AVANZADO"
        title="Entrenamiento multideportivo"
        subtitle="Explora estructuras por disciplina, revisa tu carga y registra sesiones con seguimiento de estado."
      />
      <ErrorBox error={error} />
      <Card>
        <Text style={styles.cardTitle}>Generar blueprint deportivo</Text>
        <Text style={styles.body}>
          El motor genera una estructura orientativa con fases y progresión. No
          crea ni guarda automáticamente un plan en tu biblioteca.
        </Text>
        <Chips
          label="Disciplina"
          value={discipline}
          onChange={setDiscipline}
          values={disciplines}
        />
        <Chips
          label="Nivel"
          value={level}
          onChange={setLevel}
          values={levels}
        />
        <Chips
          label="Duración"
          value={weeks}
          onChange={setWeeks}
          values={["2", "3", "4", "6", "8", "12"].map((v) => ({
            value: v,
            label: `${v} semanas`,
          }))}
        />
        <Button
          title="Generar estructura"
          loading={busy}
          onPress={() => void generate()}
        />
      </Card>
      {blueprint && (
        <>
          <Section title="Estructura generada" />
          <Card>
            <Text style={styles.cardTitle}>
              {disciplineLabels[blueprint.discipline] || blueprint.discipline}
            </Text>
            <Text style={styles.caption}>
              {blueprint.weeks.length} semanas ·{" "}
              {blueprint.catalogue_codes.length} movimientos catalogados
            </Text>
            {blueprint.weeks.map((week) => (
              <View
                key={week.week}
                style={{
                  gap: 5,
                  paddingVertical: 10,
                  borderBottomWidth: 1,
                  borderBottomColor: "#2B3A32",
                }}
              >
                <Text style={styles.eyebrow}>
                  SEMANA {week.week} · {week.phase.toUpperCase()}
                </Text>
                <Text style={styles.body}>
                  Esfuerzo orientativo: RPE {format(week.effort_rpe, 1)} ·
                  Multiplicador de volumen {format(week.set_multiplier, 2)}
                </Text>
                <Text style={styles.caption}>{week.progression_note}</Text>
                {blueprint.weekly_schedule
                  .find((x) => x.week === week.week)
                  ?.sessions.map((session, index) => (
                    <Text key={index} style={styles.caption}>
                      •{" "}
                      {String(session.focus || session.discipline || "Sesión")}{" "}
                      {session.main
                        ? "· intervalos estructurados"
                        : session.exercises
                          ? `· ${(session.exercises as unknown[]).length} ejercicios`
                          : ""}
                    </Text>
                  ))}
              </View>
            ))}
            <Notice>
              Esta es una plantilla del motor, no una prescripción médica ni un
              plan persistido. Ajusta la carga a tu experiencia, técnica y
              recuperación.
            </Notice>
          </Card>
        </>
      )}
      <Section title="Análisis de carga muscular · 7 días" />
      <Card>
        {volume.isPending ? (
          <Loading />
        ) : volume.error ? (
          <ErrorBox
            error={message(volume.error)}
            retry={() => void volume.refetch()}
          />
        ) : (
          <>
            {Object.entries(volume.data.volume || {})
              .filter(([, v]) => v > 0)
              .map(([muscle, value]) => (
                <Row
                  key={muscle}
                  title={muscle.replaceAll("_", " ")}
                  subtitle={`${format(value, 1)} series efectivas estimadas`}
                />
              ))}
            {!Object.values(volume.data.volume || {}).some((v) => v > 0) && (
              <Text style={styles.body}>
                Todavía no hay suficiente actividad reconocida para calcular
                volumen muscular.
              </Text>
            )}
            <Notice>{volume.data.notice}</Notice>
          </>
        )}
      </Card>
      <Section title="Rendimiento acumulado" />
      <Card>
        {performance.isPending ? (
          <Loading />
        ) : performance.error ? (
          <ErrorBox
            error={message(performance.error)}
            retry={() => void performance.refetch()}
          />
        ) : (
          <>
            <View style={styles.grid}>
              <View style={{ flex: 1 }}>
                <Text style={styles.stat}>{performance.data.sessions}</Text>
                <Text style={styles.caption}>Sesiones analizadas</Text>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.stat}>
                  {format(performance.data.weekly_load, 1)}
                </Text>
                <Text style={styles.caption}>Carga reciente (UA)</Text>
              </View>
            </View>
            <Text style={styles.body}>
              Tendencia:{" "}
              {performance.data.trend === "increasing"
                ? "En aumento"
                : performance.data.trend === "decreasing"
                  ? "En descenso"
                  : performance.data.trend === "stable"
                    ? "Estable"
                    : "Datos insuficientes"}
            </Text>
            <Notice>
              La carga se calcula mediante RPE × duración. No es una predicción
              de lesiones ni un diagnóstico de fatiga.
            </Notice>
          </>
        )}
      </Card>
      <Section title="Catálogo de movimientos" />
      <Card>
        {taxonomy.isPending ? (
          <Loading />
        ) : taxonomy.error ? (
          <ErrorBox
            error={message(taxonomy.error)}
            retry={() => void taxonomy.refetch()}
          />
        ) : (
          <>
            <Text style={styles.body}>
              {taxonomy.data.exercises.length} movimientos clasificados para el
              análisis de entrenamiento.
            </Text>
            {taxonomy.data.discipline_catalogue[discipline]?.map((code) => (
              <Row
                key={code}
                title={code.replaceAll("_", " ")}
                subtitle={
                  taxonomy.data.exercises.find((x) => x.code === code)
                    ?.movement_pattern || "Movimiento"
                }
              />
            ))}
            <Notice>
              Las series primarias cuentan como 1 y las secundarias como 0.5;
              solo se incluyen esfuerzos con RPE suficiente según la metodología
              del backend.
            </Notice>
          </>
        )}
      </Card>
      <Section title="Sesiones en curso e historial" />
      <Card>
        {sessions.isPending ? (
          <Loading />
        ) : sessions.error ? (
          <ErrorBox
            error={message(sessions.error)}
            retry={() => void sessions.refetch()}
          />
        ) : (
          <>
            {sessions.data
              .filter((s) => s.status === "IN_PROGRESS")
              .map((s) => (
                <View key={s.id} style={{ gap: 8, paddingVertical: 12 }}>
                  <Text style={styles.cardTitle}>Sesión #{s.id}</Text>
                  <Text style={styles.caption}>
                    Iniciada: {new Date(s.started_at).toLocaleString()}
                  </Text>
                  <View style={styles.wrap}>
                    <Button
                      title="Completar"
                      loading={busy}
                      onPress={() => void finishSession(s.id, "complete")}
                    />
                    <Button
                      title="Cancelar"
                      secondary
                      loading={busy}
                      onPress={() => void finishSession(s.id, "cancel")}
                    />
                  </View>
                </View>
              ))}
            {sessions.data
              .slice()
              .reverse()
              .slice(0, 8)
              .map((s) => (
                <Row
                  key={s.id}
                  title={`Sesión #${s.id} · ${s.status}`}
                  subtitle={new Date(s.started_at).toLocaleString()}
                />
              ))}
            {!sessions.data.length && (
              <Text style={styles.body}>
                Todavía no has iniciado sesiones desde este módulo.
              </Text>
            )}
          </>
        )}
      </Card>
      <Section title="Iniciar una sesión" />
      <Card>
        {workouts.isPending ? (
          <Loading />
        ) : workouts.error ? (
          <ErrorBox
            error={message(workouts.error)}
            retry={() => void workouts.refetch()}
          />
        ) : workouts.data.length ? (
          workouts.data
            .slice(0, 8)
            .map((w) => (
              <Row
                key={w.id}
                title={w.name}
                subtitle={disciplineLabels[w.discipline] || w.discipline}
                right={
                  <Button
                    title="Iniciar"
                    secondary
                    loading={busy}
                    onPress={() => void startSession(w.id)}
                  />
                }
              />
            ))
        ) : (
          <Text style={styles.body}>
            Crea primero una sesión en la pestaña Entreno.
          </Text>
        )}
      </Card>
    </Screen>
  );
}
