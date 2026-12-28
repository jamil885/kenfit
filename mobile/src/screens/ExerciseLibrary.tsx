import { useState } from "react";
import { Alert, Text } from "react-native";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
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
  Notice,
  styles,
} from "../components/ui";
import { request } from "../lib/api";
import {
  message,
  exerciseDisplayName,
  exerciseDisplayInstructions,
} from "../lib/utils";
import type { RootStackParams, Exercise } from "../types";
export function ExerciseLibraryScreen({
  navigation,
}: NativeStackScreenProps<RootStackParams, "ExerciseLibrary">) {
  const cache = useQueryClient();
  const [selected, setSelected] = useState<Exercise | null>(null),
    [name, setName] = useState(""),
    [description, setDescription] = useState(""),
    [discipline, setDiscipline] = useState("strength"),
    [equipment, setEquipment] = useState(""),
    [difficulty, setDifficulty] = useState(""),
    [instructions, setInstructions] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState<string | null>(null);
  const exercises = useQuery({
    queryKey: ["exercises"],
    queryFn: ({ signal }) => request<Exercise[]>("/exercises", { signal }),
  });
  const choose = (item: Exercise) => {
    setSelected(item);
    setName(item.name);
    setDescription(item.description || "");
    setDiscipline(item.discipline);
    setEquipment(item.equipment || "");
    setDifficulty(item.difficulty || "");
    setInstructions(item.instructions || "");
    setError(null);
  };
  const clear = () => {
    setSelected(null);
    setName("");
    setDescription("");
    setDiscipline("strength");
    setEquipment("");
    setDifficulty("");
    setInstructions("");
  };
  const save = async () => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    try {
      await request(`/exercises/${selected.id}`, {
        method: "PATCH",
        body: {
          name: name.trim(),
          description: description.trim() || null,
          discipline,
          exercise_type: selected.exercise_type,
          modality: selected.modality,
          equipment: equipment.trim() || null,
          difficulty: difficulty.trim() || null,
          instructions: instructions.trim() || null,
          muscle_groups: selected.muscle_groups,
        },
      });
      clear();
      await cache.invalidateQueries({ queryKey: ["exercises"] });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const duplicate = async () => {
    if (!selected) return;
    setBusy(true);
    try {
      await request(`/exercises/${selected.id}/duplicate`, { method: "POST" });
      clear();
      await cache.invalidateQueries({ queryKey: ["exercises"] });
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const remove = () => {
    if (!selected) return;
    Alert.alert(
      "Eliminar ejercicio",
      "Esta acción solo está disponible para ejercicios propios y puede afectar contenido que los use.",
      [
        { text: "Cancelar", style: "cancel" },
        {
          text: "Eliminar",
          style: "destructive",
          onPress: () => {
            setBusy(true);
            void request(`/exercises/${selected.id}`, { method: "DELETE" })
              .then(async () => {
                clear();
                await cache.invalidateQueries({ queryKey: ["exercises"] });
              })
              .catch((e) => setError(message(e)))
              .finally(() => setBusy(false));
          },
        },
      ],
    );
  };
  return (
    <Screen
      onRefresh={() => void exercises.refetch()}
      refreshing={exercises.isRefetching}
    >
      <Heading
        eyebrow="CATÁLOGO"
        title="Mis ejercicios"
        subtitle="Consulta el catálogo y administra los ejercicios que te pertenecen."
      />
      <Button
        title="Crear ejercicio"
        onPress={() => navigation.navigate("CreateExercise")}
      />
      <Notice>
        Los ejercicios del catálogo de KenFit pueden ser de solo lectura. La API
        valida la propiedad; no podrás modificar contenido de otros usuarios.
      </Notice>
      <Section title="Catálogo" />
      {exercises.isPending ? (
        <Loading />
      ) : exercises.error ? (
        <ErrorBox
          error={message(exercises.error)}
          retry={() => void exercises.refetch()}
        />
      ) : (
        exercises.data.map((item) => (
          <Card key={item.id}>
            <Row
              title={exerciseDisplayName(item.name)}
              subtitle={`${item.discipline} · ${item.source} · ${item.visibility}`}
              onPress={() => choose(item)}
            />
            {item.instructions && (
              <Text style={styles.caption}>
                {exerciseDisplayInstructions(item.name, item.instructions)}
              </Text>
            )}
          </Card>
        ))
      )}
      {selected ? (
        <>
          <Section title="Editar ejercicio" />
          <Card>
            <Field label="Nombre" value={name} onChangeText={setName} />
            <Field
              label="Descripción"
              value={description}
              onChangeText={setDescription}
              multiline
            />
            <Field
              label="Disciplina"
              value={discipline}
              onChangeText={setDiscipline}
            />
            <Field
              label="Equipo"
              value={equipment}
              onChangeText={setEquipment}
            />
            <Field
              label="Dificultad"
              value={difficulty}
              onChangeText={setDifficulty}
            />
            <Field
              label="Indicaciones"
              value={instructions}
              onChangeText={setInstructions}
              multiline
            />
            <ErrorBox error={error} />
            <Button
              title="Guardar cambios"
              loading={busy}
              disabled={selected.owner_id === null}
              onPress={() => void save()}
            />
            <Button
              title="Duplicar a mi biblioteca"
              secondary
              disabled={busy}
              onPress={() => void duplicate()}
            />
            <Button
              title="Eliminar ejercicio propio"
              secondary
              disabled={busy || selected.owner_id === null}
              onPress={remove}
            />
            <Button
              title="Cerrar edición"
              secondary
              disabled={busy}
              onPress={clear}
            />
          </Card>
        </>
      ) : null}
    </Screen>
  );
}
