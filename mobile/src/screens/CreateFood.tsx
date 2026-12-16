import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { useQueryClient } from "@tanstack/react-query";
import {
  Screen,
  Heading,
  Field,
  Button,
  ErrorBox,
  Notice,
} from "../components/ui";
import { request } from "../lib/api";
import { numeric, optionalNumber, message } from "../lib/utils";
import type { RootStackParams, Food } from "../types";

export function CreateFoodScreen({
  navigation,
  route,
}: NativeStackScreenProps<RootStackParams, "CreateFood">) {
  const cache = useQueryClient();
  const foodId = route.params?.foodId;
  const existing = useQuery({
    queryKey: ["food", foodId],
    queryFn: ({ signal }) =>
      request<Food>(`/nutrition/foods/${foodId}`, { signal }),
    enabled: !!foodId,
  });
  const [name, setName] = useState(""),
    [calories, setCalories] = useState(""),
    [protein, setProtein] = useState(""),
    [carbs, setCarbs] = useState(""),
    [fat, setFat] = useState(""),
    [serving, setServing] = useState(""),
    [reference, setReference] = useState(""),
    [category, setCategory] = useState(""),
    [preparation, setPreparation] = useState(""),
    [region, setRegion] = useState(""),
    [aliases, setAliases] = useState(""),
    [fiber, setFiber] = useState(""),
    [sugars, setSugars] = useState(""),
    [saturatedFat, setSaturatedFat] = useState(""),
    [sodium, setSodium] = useState(""),
    [cholesterol, setCholesterol] = useState(""),
    [potassium, setPotassium] = useState(""),
    [calcium, setCalcium] = useState(""),
    [iron, setIron] = useState("");
  const [busy, setBusy] = useState(false),
    [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const food = existing.data;
    if (!food) return;
    setName(food.name);
    setCalories(String(food.calories ?? ""));
    setProtein(String(food.protein_g ?? ""));
    setCarbs(String(food.carbs_g ?? ""));
    setFat(String(food.fat_g ?? ""));
    setServing(String(food.serving_grams ?? ""));
    setReference(food.reference ?? "");
    setCategory(food.category ?? "");
    setPreparation(food.preparation ?? "");
    setRegion(food.region ?? "");
    setAliases((food.aliases ?? []).join(", "));
    setFiber(String(food.fiber_g ?? ""));
    setSugars(String(food.sugars_g ?? ""));
    setSaturatedFat(String(food.saturated_fat_g ?? ""));
    setSodium(String(food.sodium_mg ?? ""));
    setCholesterol(String(food.cholesterol_mg ?? ""));
    setPotassium(String(food.potassium_mg ?? ""));
    setCalcium(String(food.calcium_mg ?? ""));
    setIron(String(food.iron_mg ?? ""));
  }, [existing.data]);

  const save = async () => {
    setBusy(true);
    setError(null);
    try {
      if (name.trim().length < 2)
        throw new Error("Ingresa un nombre para el alimento.");
      await request("/nutrition/foods", {
        method: "POST",
        body: {
          name: name.trim(),
          calories: numeric(calories, "Calorías", 0, 10000),
          protein_g: numeric(protein, "Proteína", 0, 1000),
          carbs_g: numeric(carbs, "Carbohidratos", 0, 2000),
          fat_g: numeric(fat, "Grasas", 0, 1000),
          serving_grams: optionalNumber(serving, "Porción", 0.1, 10000) ?? null,
          reference: reference.trim() || null,
          category: category.trim() || null,
          preparation: preparation.trim() || null,
          region: region.trim() || null,
          aliases: aliases.trim()
            ? aliases
                .split(",")
                .map((alias) => alias.trim())
                .filter(Boolean)
                .slice(0, 20)
            : null,
          fiber_g: optionalNumber(fiber, "Fibra", 0, 1000) ?? null,
          sugars_g: optionalNumber(sugars, "Azúcares", 0, 1000) ?? null,
          saturated_fat_g:
            optionalNumber(saturatedFat, "Grasa saturada", 0, 1000) ?? null,
          sodium_mg: optionalNumber(sodium, "Sodio", 0, 100000) ?? null,
          cholesterol_mg:
            optionalNumber(cholesterol, "Colesterol", 0, 10000) ?? null,
          potassium_mg: optionalNumber(potassium, "Potasio", 0, 100000) ?? null,
          calcium_mg: optionalNumber(calcium, "Calcio", 0, 100000) ?? null,
          iron_mg: optionalNumber(iron, "Hierro", 0, 10000) ?? null,
        },
      });
      await cache.invalidateQueries({ queryKey: ["foods"] });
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
        eyebrow="TU CATÁLOGO"
        title={foodId ? "Editar alimento" : "Un alimento propio"}
        subtitle={
          foodId
            ? "Actualiza los datos de tu alimento."
            : "Usa los valores de su etiqueta o una fuente verificada."
        }
      />
      <Notice>
        Todos los valores nutricionales deben corresponder a 100 gramos de
        alimento, aunque la etiqueta muestre otra porción. Deja en blanco los
        nutrientes que no aparezcan en la fuente.
      </Notice>
      <ErrorBox error={error} />
      <Field
        label="Nombre del alimento"
        value={name}
        onChangeText={setName}
        maxLength={250}
      />
      <Field
        label="Calorías por 100 g"
        value={calories}
        onChangeText={setCalories}
        keyboardType="decimal-pad"
      />
      <Field
        label="Proteína por 100 g"
        value={protein}
        onChangeText={setProtein}
        keyboardType="decimal-pad"
      />
      <Field
        label="Carbohidratos por 100 g"
        value={carbs}
        onChangeText={setCarbs}
        keyboardType="decimal-pad"
      />
      <Field
        label="Grasas por 100 g"
        value={fat}
        onChangeText={setFat}
        keyboardType="decimal-pad"
      />
      <Field
        label="Fibra por 100 g (opcional)"
        value={fiber}
        onChangeText={setFiber}
        keyboardType="decimal-pad"
      />
      <Field
        label="Azúcares por 100 g (opcional)"
        value={sugars}
        onChangeText={setSugars}
        keyboardType="decimal-pad"
      />
      <Field
        label="Grasa saturada por 100 g (opcional)"
        value={saturatedFat}
        onChangeText={setSaturatedFat}
        keyboardType="decimal-pad"
      />
      <Field
        label="Sodio por 100 g, mg (opcional)"
        value={sodium}
        onChangeText={setSodium}
        keyboardType="decimal-pad"
      />
      <Field
        label="Colesterol por 100 g, mg (opcional)"
        value={cholesterol}
        onChangeText={setCholesterol}
        keyboardType="decimal-pad"
      />
      <Field
        label="Potasio por 100 g, mg (opcional)"
        value={potassium}
        onChangeText={setPotassium}
        keyboardType="decimal-pad"
      />
      <Field
        label="Calcio por 100 g, mg (opcional)"
        value={calcium}
        onChangeText={setCalcium}
        keyboardType="decimal-pad"
      />
      <Field
        label="Hierro por 100 g, mg (opcional)"
        value={iron}
        onChangeText={setIron}
        keyboardType="decimal-pad"
      />
      <Field
        label="Peso de una porción (g), opcional"
        value={serving}
        onChangeText={setServing}
        keyboardType="decimal-pad"
      />
      <Field
        label="Categoría (opcional)"
        value={category}
        onChangeText={setCategory}
        maxLength={100}
      />
      <Field
        label="Preparación (opcional)"
        value={preparation}
        onChangeText={setPreparation}
        maxLength={100}
      />
      <Field
        label="Región o país de referencia (opcional)"
        value={region}
        onChangeText={setRegion}
        maxLength={100}
      />
      <Field
        label="Nombres alternativos, separados por comas"
        value={aliases}
        onChangeText={setAliases}
        maxLength={500}
      />
      <Field
        label="Fuente o referencia, opcional"
        value={reference}
        onChangeText={setReference}
        maxLength={255}
      />
      <Button
        title={foodId ? "Guardar cambios" : "Guardar alimento"}
        loading={busy}
        onPress={() => void save()}
      />
    </Screen>
  );
}
