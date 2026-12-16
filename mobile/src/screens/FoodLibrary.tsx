import { useQuery } from "@tanstack/react-query";
import {
  Screen,
  Heading,
  Card,
  Row,
  Loading,
  ErrorBox,
  Notice,
} from "../components/ui";
import { request } from "../lib/api";
import { message } from "../lib/utils";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParams, Food } from "../types";
export function FoodLibraryScreen({
  navigation,
}: NativeStackScreenProps<RootStackParams, "FoodLibrary">) {
  const foods = useQuery({
    queryKey: ["foods"],
    queryFn: ({ signal }) =>
      request<Food[]>("/nutrition/foods?limit=100", { signal }),
  });
  return (
    <Screen
      onRefresh={() => void foods.refetch()}
      refreshing={foods.isRefetching}
    >
      <Heading
        eyebrow="NUTRICIÓN"
        title="Biblioteca de alimentos"
        subtitle="Edita los alimentos que has creado. Los alimentos del catálogo compartido son de solo lectura."
      />
      <Notice>
        Solo los alimentos cuyo owner_id coincide con tu cuenta pueden editarse.
        La API aplica esta restricción.
      </Notice>
      {foods.isPending ? (
        <Loading />
      ) : foods.error ? (
        <ErrorBox error={message(foods.error)} />
      ) : (
        foods.data
          .filter((f) => f.owner_id !== null)
          .map((food) => (
            <Card key={food.id}>
              <Row
                title={food.name}
                subtitle={`${food.calories ?? "—"} kcal / 100 g · ${food.data_quality}`}
                onPress={() =>
                  navigation.navigate("CreateFood", { foodId: food.id })
                }
              />
            </Card>
          ))
      )}
    </Screen>
  );
}
