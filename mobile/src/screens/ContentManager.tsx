import { useEffect, useState } from "react";
import { Alert, Text } from "react-native";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Screen,
  Heading,
  Card,
  Button,
  Field,
  ErrorBox,
  Loading,
  Section,
  Row,
  Chips,
  Notice,
  styles,
} from "../components/ui";
import { request, allPages } from "../lib/api";
import { message } from "../lib/utils";
import type { Plan, Split, Workout } from "../types";

type Mode = "split" | "plan";
export function ContentManagerScreen() {
  const cache = useQueryClient();
  const [mode, setMode] = useState<Mode>("split");
  const [selected, setSelected] = useState<Split | Plan | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [cycleDays, setCycleDays] = useState("7");
  const [weeks, setWeeks] = useState("4");
  const [goal, setGoal] = useState("general_fitness");
  const [splitId, setSplitId] = useState("");
  const [daysJson, setDaysJson] = useState(
    '[{"day":1,"workout_id":null,"label":"Entrenamiento A"},{"day":2,"workout_id":null,"label":"Descanso"}]',
  );
  const [scheduleJson, setScheduleJson] = useState(
    '[{"week":1,"day":1,"workout_id":1,"phase":"base"}]',
  );
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const splits = useQuery({
    queryKey: ["splits"],
    queryFn: ({ signal }) => allPages<Split>("/splits", signal),
  });
  const plans = useQuery({
    queryKey: ["plans"],
    queryFn: ({ signal }) => allPages<Plan>("/training-plans", signal),
  });
  const workouts = useQuery({
    queryKey: ["workouts"],
    queryFn: ({ signal }) => allPages<Workout>("/workouts", signal),
  });
  useEffect(() => {
    setSelected(null);
    setName("");
    setDescription("");
  }, [mode]);
  const choose = (item: Split | Plan) => {
    setSelected(item);
    setName(item.name);
    setDescription(item.description || "");
    if (mode === "split" && "cycle_days" in item) {
      setCycleDays(String(item.cycle_days));
      setDaysJson(JSON.stringify(item.days, null, 2));
    } else if (mode === "plan" && "weeks" in item) {
      setWeeks(String(item.weeks));
      setGoal(item.goal);
      setSplitId(item.split_id ? String(item.split_id) : "");
      setScheduleJson(JSON.stringify(item.schedule, null, 2));
    }
    setError(null);
  };
  const clear = () => {
    setSelected(null);
    setName("");
    setDescription("");
  };
  const save = async () => {
    setBusy(true);
    setError(null);
    try {
      if (selected && selected.owner_id === null)
        throw new Error(
          "Este contenido pertenece a KenFit. Duplícalo para crear tu propia versión editable.",
        );
      if (name.trim().length < 2)
        throw new Error("El nombre debe tener al menos 2 caracteres.");
      const body =
        mode === "split"
          ? {
              name: name.trim(),
              description: description.trim() || null,
              cycle_days: Number(cycleDays),
              days: JSON.parse(daysJson),
            }
          : {
              name: name.trim(),
              description: description.trim() || null,
              weeks: Number(weeks),
              goal: goal.trim(),
              split_id: splitId.trim() ? Number(splitId) : null,
              schedule: JSON.parse(scheduleJson),
            };
      await request(
        mode === "split"
          ? selected
            ? `/splits/${selected.id}`
            : "/splits"
          : selected
            ? `/training-plans/${selected.id}`
            : "/training-plans",
        { method: selected ? "PUT" : "POST", body },
      );
      clear();
      await Promise.all([
        cache.invalidateQueries({ queryKey: ["splits"] }),
        cache.invalidateQueries({ queryKey: ["plans"] }),
      ]);
    } catch (e) {
      setError(
        e instanceof SyntaxError
          ? "El JSON no es válido. Revisa la estructura indicada."
          : message(e),
      );
    } finally {
      setBusy(false);
    }
  };
  const duplicate = async () => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    try {
      await request(
        `/${mode === "split" ? "splits" : "training-plans"}/${selected.id}/duplicate`,
        { method: "POST" },
      );
      clear();
      await cache.invalidateQueries({
        queryKey: [mode === "split" ? "splits" : "plans"],
      });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const archive = () => {
    if (!selected) return;
    Alert.alert(
      "Archivar contenido",
      "Dejará de aparecer como contenido activo. No se elimina el historial asociado.",
      [
        { text: "Cancelar", style: "cancel" },
        {
          text: "Archivar",
          style: "destructive",
          onPress: () => {
            setBusy(true);
            void request(
              `/${mode === "split" ? "splits" : "training-plans"}/${selected.id}`,
              { method: "DELETE" },
            )
              .then(async () => {
                clear();
                await cache.invalidateQueries({
                  queryKey: [mode === "split" ? "splits" : "plans"],
                });
              })
              .catch((e) => setError(message(e)))
              .finally(() => setBusy(false));
          },
        },
      ],
    );
  };
  const items = mode === "split" ? splits.data || [] : plans.data || [];
  return (
    <Screen>
      <Heading
        eyebrow="TU BIBLIOTECA"
        title="Estructura de entrenamiento"
        subtitle="Crea, modifica, duplica o archiva tus distribuciones y planes."
      />
      <Chips
        label="Tipo de contenido"
        value={mode}
        onChange={(v) => setMode(v as Mode)}
        values={[
          { value: "split", label: "Splits" },
          { value: "plan", label: "Planes" },
        ]}
      />
      <Section
        title={mode === "split" ? "Tus splits" : "Tus planes"}
        action="Nuevo"
        onAction={clear}
      />
      {(mode === "split" ? splits.isPending : plans.isPending) ? (
        <Loading />
      ) : (mode === "split" ? splits.error : plans.error) ? (
        <ErrorBox
          error={message(mode === "split" ? splits.error : plans.error)}
        />
      ) : (
        items.map((item) => (
          <Card key={item.id}>
            <Row
              title={item.name}
              subtitle={
                mode === "split"
                  ? `${(item as Split).cycle_days} días · ${(item as Split).days.length} elementos`
                  : `${(item as Plan).weeks} semanas · ${(item as Plan).schedule.length} sesiones`
              }
              onPress={() => choose(item as Split | Plan)}
            />
          </Card>
        ))
      )}
      <Section title={selected ? "Editar contenido" : "Crear contenido"} />
      <Card>
        <Field
          label="Nombre"
          value={name}
          onChangeText={setName}
          maxLength={100}
        />
        <Field
          label="Descripción"
          value={description}
          onChangeText={setDescription}
          multiline
          maxLength={4000}
        />
        {mode === "split" ? (
          <>
            <Field
              label="Duración del ciclo (1–28 días)"
              value={cycleDays}
              onChangeText={setCycleDays}
              keyboardType="number-pad"
            />
            <Field
              label="Días (JSON)"
              value={daysJson}
              onChangeText={setDaysJson}
              multiline
            />
            <Notice>
              Usa objetos con day, workout_id (o null) y label. Cada día debe
              ser único y estar dentro del ciclo.
            </Notice>
          </>
        ) : (
          <>
            <Field
              label="Duración (semanas)"
              value={weeks}
              onChangeText={setWeeks}
              keyboardType="number-pad"
            />
            <Field
              label="Objetivo (código)"
              value={goal}
              onChangeText={setGoal}
            />
            <Field
              label="ID de split (opcional)"
              value={splitId}
              onChangeText={setSplitId}
              keyboardType="number-pad"
            />
            <Field
              label="Calendario semanal (JSON)"
              value={scheduleJson}
              onChangeText={setScheduleJson}
              multiline
            />
            <Notice>
              Usa objetos con week, day, workout_id y phase. Los workout_id
              deben existir en tu biblioteca.
            </Notice>
            {workouts.data?.length ? (
              <Text style={styles.caption}>
                Sesiones disponibles:{" "}
                {workouts.data.map((w) => `${w.id}: ${w.name}`).join(" · ")}
              </Text>
            ) : null}
          </>
        )}
        <ErrorBox error={error} />
        <Button
          title={busy ? "Guardando…" : selected ? "Guardar cambios" : "Crear"}
          loading={busy}
          disabled={!!selected && selected.owner_id === null}
          onPress={() => void save()}
        />
        {selected ? (
          <>
            <Button
              title="Duplicar"
              secondary
              disabled={busy}
              onPress={() => void duplicate()}
            />
            <Button
              title="Archivar"
              secondary
              disabled={busy || selected.owner_id === null}
              onPress={archive}
            />
            <Button
              title="Dejar de editar"
              secondary
              disabled={busy}
              onPress={clear}
            />
          </>
        ) : null}
      </Card>
    </Screen>
  );
}
