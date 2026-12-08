import { useEffect, useState } from "react";
import { Alert, Text, View } from "react-native";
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
  Notice,
  Section,
  styles,
} from "../components/ui";
import { request } from "../lib/api";
import { today, displayDate, message } from "../lib/utils";
import type {
  RootStackParams,
  CycleSettings,
  CycleOverview,
  CyclePeriod,
  CycleDailyLog,
  CycleRecommendations,
} from "../types";

const phaseLabels: Record<string, string> = {
  menstrual_estimated: "Menstrual (estimada)",
  follicular_estimated: "Folicular (estimada)",
  ovulatory_window_estimated: "Ventana ovulatoria (estimada)",
  luteal_estimated: "Lútea (estimada)",
};

const symptomOptions = [
  ["cramps", "Cólicos"],
  ["headache", "Dolor de cabeza"],
  ["bloating", "Hinchazón"],
  ["fatigue", "Fatiga"],
  ["breast_tenderness", "Sensibilidad mamaria"],
  ["back_pain", "Dolor de espalda"],
  ["mood_changes", "Cambios de ánimo"],
  ["acne", "Acné"],
  ["nausea", "Náuseas"],
  ["sleep_changes", "Cambios de sueño"],
] as const;

export function CycleScreen({
  navigation,
}: NativeStackScreenProps<RootStackParams, "Cycle">) {
  const cache = useQueryClient();
  const settings = useQuery({
    queryKey: ["cycle", "settings"],
    queryFn: ({ signal }) =>
      request<CycleSettings | null>("/cycle/settings", { signal }),
  });
  const overview = useQuery({
    queryKey: ["cycle", "overview"],
    queryFn: ({ signal }) =>
      request<CycleOverview>("/cycle/overview", { signal }),
    enabled: enabled && settings.data?.enabled === true,
  });
  const periods = useQuery({
    queryKey: ["cycle", "periods"],
    queryFn: ({ signal }) =>
      request<CyclePeriod[]>("/cycle/periods", { signal }),
    enabled: enabled && settings.data?.enabled === true,
  });
  const logs = useQuery({
    queryKey: ["cycle", "logs"],
    queryFn: ({ signal }) =>
      request<CycleDailyLog[]>("/cycle/daily-logs", { signal }),
    enabled: enabled && settings.data?.enabled === true,
  });
  const recommendations = useQuery({
    queryKey: ["cycle", "recommendations"],
    queryFn: ({ signal }) =>
      request<CycleRecommendations>("/cycle/recommendations", { signal }),
    enabled: enabled && settings.data?.enabled === true,
  });
  const [enabled, setEnabled] = useState(false);
  const [cycleLength, setCycleLength] = useState("28");
  const [periodLength, setPeriodLength] = useState("5");
  const [periodStart, setPeriodStart] = useState("");
  const [periodEnd, setPeriodEnd] = useState("");
  const [energy, setEnergy] = useState("3");
  const [pain, setPain] = useState("0");
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (settings.data) {
      setEnabled(settings.data.enabled);
      setCycleLength(String(settings.data.average_cycle_length));
      setPeriodLength(String(settings.data.average_period_length));
    }
  }, [settings.data]);

  useEffect(() => {
    if (settings.data && !settings.data.enabled) {
      cache.removeQueries({ queryKey: ["cycle", "overview"] });
      cache.removeQueries({ queryKey: ["cycle", "periods"] });
      cache.removeQueries({ queryKey: ["cycle", "logs"] });
      cache.removeQueries({ queryKey: ["cycle", "recommendations"] });
    }
  }, [settings.data, cache]);

  const todayLog = logs.data?.find((log) => log.recorded_on === today());
  useEffect(() => {
    if (todayLog) {
      setEnergy(String(todayLog.energy_level ?? 3));
      setPain(String(todayLog.pain_level ?? 0));
      setSymptoms(todayLog.symptoms);
    }
  }, [todayLog]);

  const refresh = async () => {
    await Promise.all([
      settings.refetch(),
      overview.refetch(),
      periods.refetch(),
      logs.refetch(),
      recommendations.refetch(),
    ]);
  };
  const invalidate = async () => {
    await Promise.all([cache.invalidateQueries({ queryKey: ["cycle"] })]);
  };
  const saveSettings = async (nextEnabled = enabled) => {
    setBusy(true);
    setError(null);
    try {
      await request("/cycle/settings", {
        method: "PUT",
        body: {
          enabled: nextEnabled,
          average_cycle_length: Number(cycleLength),
          average_period_length: Number(periodLength),
        },
      });
      setEnabled(nextEnabled);
      await invalidate();
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const savePeriod = async () => {
    setBusy(true);
    setError(null);
    try {
      await request("/cycle/periods", {
        method: "POST",
        body: {
          start_date: periodStart,
          end_date: periodEnd.trim() ? periodEnd : null,
        },
      });
      setPeriodStart("");
      setPeriodEnd("");
      await invalidate();
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const saveDailyLog = async () => {
    setBusy(true);
    setError(null);
    try {
      const body = {
        recorded_on: today(),
        symptoms,
        energy_level: Number(energy),
        pain_level: Number(pain),
      };
      await request(
        todayLog ? `/cycle/daily-logs/${todayLog.id}` : "/cycle/daily-logs",
        { method: todayLog ? "PATCH" : "POST", body },
      );
      await invalidate();
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  };
  const eraseData = () => {
    Alert.alert(
      "Eliminar datos de KenFit Cycle",
      "Se borrarán los registros del ciclo, periodos y síntomas de tu cuenta. Esta acción no se puede deshacer.",
      [
        { text: "Cancelar", style: "cancel" },
        {
          text: "Eliminar datos",
          style: "destructive",
          onPress: () => {
            setBusy(true);
            void request("/cycle/data", { method: "DELETE" })
              .then(async () => {
                setEnabled(false);
                setSymptoms([]);
                setEnergy("3");
                setPain("0");
                setPeriodStart("");
                setPeriodEnd("");
                cache.removeQueries({ queryKey: ["cycle", "overview"] });
                cache.removeQueries({ queryKey: ["cycle", "periods"] });
                cache.removeQueries({ queryKey: ["cycle", "logs"] });
                cache.removeQueries({ queryKey: ["cycle", "recommendations"] });
                await invalidate();
              })
              .catch((e) => setError(message(e)))
              .finally(() => setBusy(false));
          },
        },
      ],
    );
  };

  if (settings.isPending)
    return (
      <Screen>
        <Loading />
      </Screen>
    );

  return (
    <Screen
      onRefresh={() => void refresh()}
      refreshing={
        settings.isRefetching || logs.isRefetching || periods.isRefetching
      }
    >
      <Heading
        eyebrow="BIENESTAR Y ENTRENAMIENTO"
        title="KenFit Cycle"
        subtitle="Una herramienta opcional para registrar tu ciclo y adaptar las recomendaciones a cómo te sientes."
      />
      <Notice>
        Tu ciclo es información privada. KenFit Cycle está desactivado hasta que
        decidas activarlo. Las estimaciones no son diagnósticos ni confirman la
        ovulación. Si tus ciclos son irregulares o usas anticonceptivos
        hormonales, la estimación puede no representar tu situación.
      </Notice>
      <ErrorBox
        error={error || (settings.error ? message(settings.error) : null)}
      />
      <Card>
        <Text style={styles.cardTitle}>Seguimiento opcional</Text>
        <Text style={styles.body}>
          {enabled
            ? "KenFit Cycle está activo."
            : "KenFit Cycle está desactivado. Tu plan habitual no cambia."}
        </Text>
        <View style={styles.wrap}>
          <Button
            title={enabled ? "Desactivar seguimiento" : "Activar KenFit Cycle"}
            secondary={!enabled}
            loading={busy}
            onPress={() => void saveSettings(!enabled)}
          />
        </View>
        <Field
          label="Duración habitual del ciclo (21–45 días)"
          value={cycleLength}
          onChangeText={setCycleLength}
          keyboardType="number-pad"
        />
        <Field
          label="Duración habitual del periodo (2–10 días)"
          value={periodLength}
          onChangeText={setPeriodLength}
          keyboardType="number-pad"
        />
        <Button
          title="Guardar configuración"
          loading={busy}
          onPress={() => void saveSettings(enabled)}
        />
        <Text style={styles.caption}>
          Desactivar detiene las recomendaciones; no borra tus registros. Puedes
          eliminarlos en cualquier momento desde esta pantalla.
        </Text>
      </Card>

      {enabled && (
        <>
          <Section title="Tu ciclo" />
          {overview.isPending ? (
            <Loading />
          ) : overview.error ? (
            <ErrorBox
              error={message(overview.error)}
              retry={() => void overview.refetch()}
            />
          ) : (
            <Card>
              <Text style={styles.eyebrow}>FASE ESTIMADA</Text>
              <Text style={styles.cardTitle}>
                {overview.data.estimated_phase
                  ? phaseLabels[overview.data.estimated_phase] ||
                    "Fase no disponible"
                  : "Sin estimación todavía"}
              </Text>
              {overview.data.cycle_day != null && (
                <Text style={styles.body}>
                  Día {overview.data.cycle_day} del ciclo
                </Text>
              )}
              {overview.data.next_period_start && (
                <Text style={styles.body}>
                  Próximo periodo estimado:{" "}
                  {displayDate(overview.data.next_period_start)}
                </Text>
              )}
              <Notice>{overview.data.notice}</Notice>
            </Card>
          )}

          <Section title="Registrar periodo" />
          <Card>
            <Field
              label="Fecha de inicio (AAAA-MM-DD)"
              value={periodStart}
              onChangeText={setPeriodStart}
              placeholder="2026-12-01"
              maxLength={10}
            />
            <Field
              label="Fecha de finalización (opcional)"
              value={periodEnd}
              onChangeText={setPeriodEnd}
              placeholder="2026-12-05"
              maxLength={10}
            />
            <Button
              title="Guardar periodo"
              loading={busy}
              disabled={!periodStart.trim()}
              onPress={() => void savePeriod()}
            />
            {periods.data?.length ? (
              <View>
                <Text style={styles.label}>Registros anteriores</Text>
                {periods.data.slice(0, 6).map((period) => (
                  <Text key={period.id} style={styles.body}>
                    {displayDate(period.start_date)}
                    {period.end_date
                      ? ` – ${displayDate(period.end_date)}`
                      : " – finalización no registrada"}
                  </Text>
                ))}
              </View>
            ) : (
              <Text style={styles.caption}>
                Aún no tienes periodos registrados.
              </Text>
            )}
          </Card>

          <Section title="¿Cómo te sientes hoy?" />
          <Card>
            <Text style={styles.body}>
              Registra tu bienestar para recibir una recomendación más útil.
              Puedes cambiarla durante el día.
            </Text>
            <Text style={styles.label}>Energía</Text>
            <View style={styles.wrap}>
              {["1", "2", "3", "4", "5"].map((value) => (
                <Button
                  key={value}
                  title={value}
                  secondary={energy !== value}
                  onPress={() => setEnergy(value)}
                />
              ))}
            </View>
            <Text style={styles.caption}>1 = muy baja · 5 = muy alta</Text>
            <Text style={styles.label}>Dolor o molestias</Text>
            <View style={styles.wrap}>
              {["0", "1", "2", "3", "4", "5"].map((value) => (
                <Button
                  key={value}
                  title={value}
                  secondary={pain !== value}
                  onPress={() => setPain(value)}
                />
              ))}
            </View>
            <Text style={styles.caption}>0 = ninguno · 5 = muy intenso</Text>
            <Text style={styles.label}>Síntomas (puedes elegir varios)</Text>
            <View style={styles.wrap}>
              {symptomOptions.map(([value, label]) => (
                <Button
                  key={value}
                  title={(symptoms.includes(value) ? "✓ " : "") + label}
                  secondary={!symptoms.includes(value)}
                  onPress={() =>
                    setSymptoms((current) =>
                      current.includes(value)
                        ? current.filter((item) => item !== value)
                        : [...current, value],
                    )
                  }
                />
              ))}
            </View>
            <Button
              title={
                todayLog
                  ? "Actualizar registro de hoy"
                  : "Guardar bienestar de hoy"
              }
              loading={busy}
              onPress={() => void saveDailyLog()}
            />
          </Card>

          <Section title="Recomendaciones" />
          {recommendations.isPending ? (
            <Loading />
          ) : recommendations.error ? (
            <ErrorBox
              error={message(recommendations.error)}
              retry={() => void recommendations.refetch()}
            />
          ) : (
            <Card>
              <Text style={styles.eyebrow}>ENTRENAMIENTO</Text>
              <Text style={styles.cardTitle}>
                {recommendations.data.training_adjustment === "recovery"
                  ? "Prioriza recuperación"
                  : recommendations.data.training_adjustment === "adjust"
                    ? "Ajusta tu sesión"
                    : recommendations.data.training_adjustment === "maintain"
                      ? "Puedes mantener tu plan"
                      : "Escucha cómo te sientes"}
              </Text>
              <Text style={styles.body}>
                {recommendations.data.training_message}
              </Text>
              <Text style={styles.eyebrow}>NUTRICIÓN</Text>
              {recommendations.data.nutrition_guidance.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Notice>{recommendations.data.notice}</Notice>
            </Card>
          )}
        </>
      )}
      <Button
        title="Eliminar todos mis datos de Cycle"
        secondary
        disabled={busy}
        onPress={eraseData}
      />
      <Button
        title="Volver al perfil"
        secondary
        onPress={() => navigation.goBack()}
      />
    </Screen>
  );
}
