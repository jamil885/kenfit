import { useEffect, useState } from "react";
import { Linking, Text } from "react-native";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import {
  Screen,
  Heading,
  Card,
  Button,
  Field,
  Chips,
  ErrorBox,
  Loading,
  Notice,
  Row,
  Empty,
  styles,
} from "../components/ui";
import { request } from "../lib/api";
import { format, mealLabels, numeric, message } from "../lib/utils";
import type { RootStackParams, Food, FoodPortion } from "../types";

const energyMethodLabel: Record<NonNullable<Food["energy_method"]>, string> = {
  atwater_specific: "Atwater específico",
  atwater_general: "Atwater general",
  legacy: "Energía USDA histórica",
};

const qualityLabel: Record<Food["data_quality"], string> = {
  analytical: "USDA · analítico",
  reference: "USDA · referencia",
  calculated: "USDA · calculado",
  label: "Etiqueta",
  estimated: "Estimado",
  user_provided: "Personalizado",
};

export function AddMealScreen({
  route,
  navigation,
}: NativeStackScreenProps<RootStackParams, "AddMeal">) {
  const cache = useQueryClient();
  const [search, setSearch] = useState(""),
    [debouncedSearch, setDebouncedSearch] = useState(""),
    [selected, setSelected] = useState<Food | null>(null),
    [meal, setMeal] = useState("lunch"),
    [unit, setUnit] = useState("grams"),
    [amount, setAmount] = useState("100"),
    [busy, setBusy] = useState(false),
    [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSearch(search.trim()), 300);
    return () => clearTimeout(timer);
  }, [search]);

  const foods = useQuery({
    queryKey: ["foods", debouncedSearch],
    queryFn: ({ signal }) =>
      request<Food[]>(
        `/nutrition/foods?limit=30&search=${encodeURIComponent(debouncedSearch)}`,
        { signal },
      ),
  });

  const portions = useQuery({
    queryKey: ["food-portions", selected?.id],
    enabled: selected !== null,
    queryFn: ({ signal }) =>
      request<FoodPortion[]>(`/nutrition/foods/${selected!.id}/portions`, {
        signal,
      }),
  });

  useEffect(() => {
    if (!selected || !portions.data?.length) return;
    const defaultPortion =
      portions.data.find((portion) => portion.is_default) ?? portions.data[0];
    if (!defaultPortion) return;
    setUnit(`portion:${defaultPortion.id}`);
    setAmount("1");
  }, [selected?.id, portions.data]);

  const selectedPortion = unit.startsWith("portion:")
    ? portions.data?.find(
        (portion) => portion.id === Number(unit.slice("portion:".length)),
      )
    : undefined;
  const quantity = Number(amount.replace(",", "."));
  const grams =
    unit === "grams"
      ? quantity
      : unit === "servings"
        ? quantity * (selected?.serving_grams ?? 0)
        : quantity * (selectedPortion?.grams ?? 0);
  const hasCompleteMacros =
    selected !== null &&
    selected.calories !== null &&
    selected.protein_g !== null &&
    selected.carbs_g !== null &&
    selected.fat_g !== null;

  const save = async () => {
    setBusy(true);
    setError(null);
    try {
      if (!selected) throw new Error("Selecciona un alimento.");
      if (!hasCompleteMacros) {
        throw new Error(
          "Este alimento tiene información nutricional incompleta y no se puede registrar.",
        );
      }
      const value = numeric(
        amount,
        "Cantidad",
        0.01,
        unit === "grams" ? 10000 : 100,
      );
      const quantityPayload =
        unit === "grams"
          ? { grams: value }
          : unit === "servings"
            ? { servings: value }
            : selectedPortion
              ? { portion_id: selectedPortion.id, quantity: value }
              : null;
      if (!quantityPayload) {
        throw new Error("Selecciona una porción válida para este alimento.");
      }
      await request("/nutrition/meals", {
        method: "POST",
        body: {
          food_id: selected.id,
          recorded_on: route.params.date,
          meal,
          ...quantityPayload,
        },
      });
      await cache.invalidateQueries({ queryKey: ["nutrition"] });
      navigation.goBack();
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Screen>
      <Heading
        eyebrow="REGISTRO DE COMIDA"
        title={selected ? "La cantidad cuenta" : "¿Qué vas a registrar?"}
        subtitle={`Registro del ${route.params.date}`}
      />
      <ErrorBox error={error} />
      {!selected ? (
        <>
          <Field
            label="Buscar alimento"
            value={search}
            onChangeText={setSearch}
            placeholder="Arroz, pollo, banana…"
          />
          {foods.isPending ? (
            <Loading />
          ) : foods.error ? (
            <ErrorBox
              error={message(foods.error)}
              retry={() => void foods.refetch()}
            />
          ) : foods.data?.length ? (
            <Card>
              {foods.data.map((food) => (
                <Row
                  key={food.id}
                  title={food.name_es || food.name}
                  subtitle={`${food.calories === null ? "N/D" : format(food.calories)} kcal / 100 g · ${qualityLabel[food.data_quality]}`}
                  onPress={() => {
                    setSelected(food);
                    setUnit("grams");
                    setAmount("100");
                  }}
                />
              ))}
            </Card>
          ) : (
            <Empty
              title="No encontramos ese alimento"
              description="Puedes registrar uno propio usando la información de su etiqueta."
            />
          )}
          <Button
            title="Crear alimento propio"
            secondary
            icon="add"
            onPress={() => navigation.navigate("CreateFood")}
          />
        </>
      ) : (
        <>
          <Card>
            <Text style={styles.cardTitle}>
              {selected.name_es || selected.name}
            </Text>
            <Text style={styles.body}>
              {selected.calories === null
                ? "Calorías no disponibles"
                : `${format(selected.calories)} kcal`}{" "}
              ·{" "}
              {selected.protein_g === null
                ? "Proteína no disponible"
                : `${format(selected.protein_g, 1)} g proteína`}{" "}
              por 100 g
            </Text>
            <Text style={styles.caption}>
              {qualityLabel[selected.data_quality]}
              {selected.source_version ? ` · ${selected.source_version}` : ""}
              {selected.category_es || selected.category
                ? ` · ${selected.category_es || selected.category}`
                : ""}
              {selected.preparation ? ` · ${selected.preparation}` : ""}
              {selected.energy_method
                ? ` · ${energyMethodLabel[selected.energy_method]}`
                : ""}
            </Text>
            {selected.data_quality === "estimated" && (
              <Notice>
                Este valor es aproximado y no está verificado. Evita usarlo como
                referencia nutricional precisa.
              </Notice>
            )}
            {selected.data_quality === "user_provided" && (
              <Notice>
                Alimento personalizado. Comprueba que los datos coincidan con su
                etiqueta o fuente original.
              </Notice>
            )}
            {!hasCompleteMacros && (
              <Notice>
                Este alimento tiene macros incompletos. No se puede registrar
                hasta contar con calorías, proteínas, carbohidratos y grasas.
              </Notice>
            )}
            {selected.reference && (
              <Text style={styles.caption}>
                Referencia: {selected.reference}
              </Text>
            )}
            {selected.source_url && (
              <Button
                title="Consultar fuente original"
                secondary
                onPress={() => void Linking.openURL(selected.source_url!)}
              />
            )}
            {[
              ["Fibra", selected.fiber_g, "g"],
              ["Azúcares", selected.sugars_g, "g"],
              ["Grasa saturada", selected.saturated_fat_g, "g"],
              ["Sodio", selected.sodium_mg, "mg"],
              ["Potasio", selected.potassium_mg, "mg"],
              ["Calcio", selected.calcium_mg, "mg"],
              ["Hierro", selected.iron_mg, "mg"],
            ]
              .filter((item) => item[1] !== null)
              .map(([label, value, unitLabel]) => (
                <Text key={String(label)} style={styles.caption}>
                  {label}: {format(Number(value), 1)} {unitLabel} / 100 g
                </Text>
              ))}
            <Button
              title="Cambiar alimento"
              secondary
              disabled={busy}
              onPress={() => setSelected(null)}
            />
          </Card>
          <Chips
            label="Comida del día"
            value={meal}
            onChange={setMeal}
            values={Object.entries(mealLabels).map(([value, label]) => ({
              value,
              label,
            }))}
          />
          {portions.isPending ? (
            <Loading />
          ) : portions.error ? (
            <ErrorBox error={message(portions.error)} />
          ) : (
            <Chips
              label="Forma de medir"
              value={unit}
              onChange={(value) => {
                setUnit(value);
                setAmount(value === "grams" ? "100" : "1");
              }}
              values={[
                { value: "grams", label: "Gramos" },
                ...(portions.data ?? []).map((portion) => ({
                  value: `portion:${portion.id}`,
                  label: `${portion.name_es || portion.name} · ${format(portion.grams, 1)} g`,
                })),
                ...(selected.serving_grams
                  ? [
                      {
                        value: "servings",
                        label: `Porción estándar · ${format(selected.serving_grams, 1)} g`,
                      },
                    ]
                  : []),
              ]}
            />
          )}
          <Field
            label={
              unit === "grams"
                ? "Cantidad (g)"
                : unit === "servings"
                  ? "Número de porciones"
                  : "Cantidad de porciones"
            }
            value={amount}
            onChangeText={setAmount}
            keyboardType="decimal-pad"
          />
          {Number.isFinite(grams) && grams > 0 && hasCompleteMacros && (
            <Card>
              <Text style={styles.eyebrow}>ESTA CANTIDAD APORTA</Text>
              <Text style={styles.stat}>
                {format((selected.calories! * grams) / 100)} kcal
              </Text>
              <Text style={styles.body}>
                {format(grams, 1)} g de alimento ·{" "}
                {format((selected.protein_g! * grams) / 100, 1)} g proteína ·{" "}
                {format((selected.carbs_g! * grams) / 100, 1)} g carbos ·{" "}
                {format((selected.fat_g! * grams) / 100, 1)} g grasas
              </Text>
            </Card>
          )}
          <Button
            title="Guardar comida"
            loading={busy}
            disabled={
              !hasCompleteMacros ||
              (unit.startsWith("portion:") &&
                (portions.isPending || Boolean(portions.error)))
            }
            onPress={() => void save()}
          />
        </>
      )}
    </Screen>
  );
}
