import { useEffect, useLayoutEffect, useState } from "react";
import { Alert, Text as NativeText, View } from "react-native";
import type { TextProps } from "react-native";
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
import { cyclePalette as cp } from "../theme";

function Text(props: TextProps) {
  return <NativeText {...props} style={[props.style, { color: cp.text }]} />;
}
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

function RatingScale({
  label,
  value,
  min = 1,
  max = 5,
  caption,
  onChange,
}: {
  label: string;
  value: string;
  min?: number;
  max?: number;
  caption: string;
  onChange: (value: string) => void;
}) {
  const values = Array.from({ length: max - min + 1 }, (_, index) =>
    String(min + index),
  );

  return (
    <View>
      <Text style={styles.label}>{label}</Text>
      <View style={styles.wrap}>
        {values.map((item) => (
          <Button
            tone="cycle"
            key={item}
            title={item}
            secondary={value !== item}
            onPress={() => onChange(item)}
          />
        ))}
      </View>
      <Text style={styles.caption}>{caption}</Text>
    </View>
  );
}

export function CycleScreen({
  navigation,
}: NativeStackScreenProps<RootStackParams, "Cycle">) {
  const cache = useQueryClient();
  const [enabled, setEnabled] = useState(false);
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
  const [cycleLength, setCycleLength] = useState("28");
  const [periodLength, setPeriodLength] = useState("5");
  const [periodStart, setPeriodStart] = useState("");
  const [periodEnd, setPeriodEnd] = useState("");
  const [editingPeriodId, setEditingPeriodId] = useState<number | null>(null);
  const [selectedLogId, setSelectedLogId] = useState<number | null>(null);
  const [logDate, setLogDate] = useState(today());
  const [energy, setEnergy] = useState("3");
  const [pain, setPain] = useState("0");
  const [readiness, setReadiness] = useState("3");
  const [sleep, setSleep] = useState("3");
  const [stress, setStress] = useState("3");
  const [recovery, setRecovery] = useState("3");
  const [symptomImpact, setSymptomImpact] = useState("0");
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useLayoutEffect(() => {
    navigation.setOptions({
      headerStyle: { backgroundColor: cp.bg },
      headerTintColor: cp.accent,
      headerTitleStyle: { color: cp.text },
    });
  }, [navigation]);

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
      setReadiness(String(todayLog.training_readiness ?? 3));
      setSleep(String(todayLog.sleep_quality ?? 3));
      setStress(String(todayLog.stress_level ?? 3));
      setRecovery(String(todayLog.recovery_level ?? 3));
      setSymptomImpact(String(todayLog.symptom_impact ?? 0));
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
      await request(
        editingPeriodId
          ? `/cycle/periods/${editingPeriodId}`
          : "/cycle/periods",
        {
          method: editingPeriodId ? "PATCH" : "POST",
          body: {
            start_date: periodStart,
            end_date: periodEnd.trim() ? periodEnd : null,
          },
        },
      );
      setPeriodStart("");
      setPeriodEnd("");
      setEditingPeriodId(null);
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
        recorded_on: logDate,
        symptoms,
        energy_level: Number(energy),
        pain_level: Number(pain),
        training_readiness: Number(readiness),
        sleep_quality: Number(sleep),
        stress_level: Number(stress),
        recovery_level: Number(recovery),
        symptom_impact: Number(symptomImpact),
      };
      await request(
        selectedLogId
          ? `/cycle/daily-logs/${selectedLogId}`
          : todayLog
            ? `/cycle/daily-logs/${todayLog.id}`
            : "/cycle/daily-logs",
        { method: selectedLogId || todayLog ? "PATCH" : "POST", body },
      );
      setSelectedLogId(null);
      setLogDate(today());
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
                setReadiness("3");
                setSleep("3");
                setStress("3");
                setRecovery("3");
                setSymptomImpact("0");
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
      <Screen tone="cycle">
        <Loading tone="cycle" />
      </Screen>
    );

  return (
    <Screen
      tone="cycle"
      onRefresh={() => void refresh()}
      refreshing={
        settings.isRefetching || logs.isRefetching || periods.isRefetching
      }
    >
      <Heading
        tone="cycle"
        eyebrow="BIENESTAR Y ENTRENAMIENTO"
        title="KenFit Cycle"
        subtitle="Una herramienta opcional para registrar tu ciclo y adaptar las recomendaciones a cómo te sientes."
      />
      <Notice tone="cycle">
        Tu ciclo es información privada. KenFit Cycle está desactivado hasta que
        decidas activarlo. Las estimaciones no son diagnósticos ni confirman la
        ovulación. Si tus ciclos son irregulares o usas anticonceptivos
        hormonales, la estimación puede no representar tu situación.
      </Notice>
      <ErrorBox
        tone="cycle"
        error={error || (settings.error ? message(settings.error) : null)}
      />
      <Card tone="cycle">
        <Text style={styles.cardTitle}>Seguimiento opcional</Text>
        <Text style={styles.body}>
          {enabled
            ? "KenFit Cycle está activo."
            : "KenFit Cycle está desactivado. Tu plan habitual no cambia."}
        </Text>
        <View style={styles.wrap}>
          <Button
            tone="cycle"
            title={enabled ? "Desactivar seguimiento" : "Activar KenFit Cycle"}
            secondary={!enabled}
            loading={busy}
            onPress={() => void saveSettings(!enabled)}
          />
        </View>
        <Field
          tone="cycle"
          label="Duración habitual del ciclo (21–45 días)"
          value={cycleLength}
          onChangeText={setCycleLength}
          keyboardType="number-pad"
        />
        <Field
          tone="cycle"
          label="Duración habitual del periodo (2–10 días)"
          value={periodLength}
          onChangeText={setPeriodLength}
          keyboardType="number-pad"
        />
        <Button
          tone="cycle"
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
          <Section tone="cycle" title="Tu ciclo" />
          {overview.isPending ? (
            <Loading tone="cycle" />
          ) : overview.error ? (
            <ErrorBox
              tone="cycle"
              error={message(overview.error)}
              retry={() => void overview.refetch()}
            />
          ) : (
            <Card tone="cycle">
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
              <Notice tone="cycle">{overview.data.notice}</Notice>
            </Card>
          )}

          <Section tone="cycle" title="Registrar periodo" />
          <Card tone="cycle">
            <Field
              tone="cycle"
              label="Fecha de inicio (AAAA-MM-DD)"
              value={periodStart}
              onChangeText={setPeriodStart}
              placeholder="2026-12-01"
              maxLength={10}
            />
            <Field
              tone="cycle"
              label="Fecha de finalización (opcional)"
              value={periodEnd}
              onChangeText={setPeriodEnd}
              placeholder="2026-12-05"
              maxLength={10}
            />
            <Button
              tone="cycle"
              title={editingPeriodId ? "Actualizar periodo" : "Guardar periodo"}
              loading={busy}
              disabled={!periodStart.trim()}
              onPress={() => void savePeriod()}
            />
            {editingPeriodId ? (
              <Button
                tone="cycle"
                secondary
                title="Eliminar periodo seleccionado"
                disabled={busy}
                onPress={() =>
                  Alert.alert(
                    "Eliminar periodo",
                    "¿Eliminar este periodo del historial?",
                    [
                      { text: "Cancelar", style: "cancel" },
                      {
                        text: "Eliminar",
                        style: "destructive",
                        onPress: () => {
                          setBusy(true);
                          void request(`/cycle/periods/${editingPeriodId}`, {
                            method: "DELETE",
                          })
                            .then(async () => {
                              setEditingPeriodId(null);
                              setPeriodStart("");
                              setPeriodEnd("");
                              await invalidate();
                            })
                            .catch((e) => setError(message(e)))
                            .finally(() => setBusy(false));
                        },
                      },
                    ],
                  )
                }
              />
            ) : null}
            {periods.data?.length ? (
              <View>
                <Text style={styles.label}>Registros anteriores</Text>
                {periods.data.map((period) => (
                  <View key={period.id} style={{ gap: 6, marginTop: 8 }}>
                    <Button
                      tone="cycle"
                      secondary
                      title={`${displayDate(period.start_date)}${period.end_date ? ` – ${displayDate(period.end_date)}` : " – sin fecha final"}`}
                      onPress={() => {
                        setEditingPeriodId(period.id);
                        setPeriodStart(period.start_date);
                        setPeriodEnd(period.end_date || "");
                      }}
                    />
                  </View>
                ))}
              </View>
            ) : (
              <Text style={styles.caption}>
                Aún no tienes periodos registrados.
              </Text>
            )}
          </Card>

          <Section tone="cycle" title="¿Cómo te sientes hoy?" />
          <Card tone="cycle">
            <Text style={styles.body}>
              Registra energía, recuperación y cómo te afecta cualquier síntoma.
              Las recomendaciones se basan en tu respuesta individual, no en una
              regla fija por fase menstrual.
            </Text>
            {selectedLogId ? (
              <Field
                tone="cycle"
                label="Fecha del registro (AAAA-MM-DD)"
                value={logDate}
                onChangeText={setLogDate}
                placeholder="2026-12-16"
                maxLength={10}
              />
            ) : null}
            <RatingScale
              label="Energía"
              value={energy}
              caption="1 = muy baja · 5 = muy alta"
              onChange={setEnergy}
            />
            <RatingScale
              label="Preparación para entrenar"
              value={readiness}
              caption="1 = nada preparada · 5 = totalmente preparada"
              onChange={setReadiness}
            />
            <RatingScale
              label="Calidad del sueño"
              value={sleep}
              caption="1 = muy mala · 5 = excelente"
              onChange={setSleep}
            />
            <RatingScale
              label="Estrés percibido"
              value={stress}
              caption="1 = muy bajo · 5 = muy alto"
              onChange={setStress}
            />
            <RatingScale
              label="Recuperación muscular y general"
              value={recovery}
              caption="1 = muy mala · 5 = excelente"
              onChange={setRecovery}
            />
            <RatingScale
              label="Dolor o molestias"
              value={pain}
              min={0}
              caption="0 = ninguno · 5 = muy intenso"
              onChange={setPain}
            />
            <RatingScale
              label="¿Cuánto afectan los síntomas a tu entrenamiento?"
              value={symptomImpact}
              min={0}
              caption="0 = nada · 5 = afectan muchísimo"
              onChange={setSymptomImpact}
            />
            <Text style={styles.label}>Síntomas (puedes elegir varios)</Text>
            <View style={styles.wrap}>
              {symptomOptions.map(([value, label]) => (
                <Button
                  tone="cycle"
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
              tone="cycle"
              title={
                selectedLogId
                  ? "Actualizar registro seleccionado"
                  : todayLog
                    ? "Actualizar registro de hoy"
                    : "Guardar bienestar de hoy"
              }
              loading={busy}
              onPress={() => void saveDailyLog()}
            />
          </Card>

          <Section tone="cycle" title="Historial de bienestar" />
          <Card tone="cycle">
            {logs.data?.length ? (
              logs.data.map((log) => (
                <View key={log.id} style={{ gap: 6, marginBottom: 10 }}>
                  <Text style={styles.body}>
                    {displayDate(log.recorded_on)} · Energía{" "}
                    {log.energy_level ?? "—"} · Dolor {log.pain_level ?? "—"}
                  </Text>
                  <View style={styles.wrap}>
                    <Button
                      tone="cycle"
                      secondary
                      title="Editar"
                      onPress={() => {
                        setSelectedLogId(log.id);
                        setLogDate(log.recorded_on);
                        setEnergy(String(log.energy_level ?? 3));
                        setPain(String(log.pain_level ?? 0));
                        setReadiness(String(log.training_readiness ?? 3));
                        setSleep(String(log.sleep_quality ?? 3));
                        setStress(String(log.stress_level ?? 3));
                        setRecovery(String(log.recovery_level ?? 3));
                        setSymptomImpact(String(log.symptom_impact ?? 0));
                        setSymptoms(log.symptoms);
                      }}
                    />
                    <Button
                      tone="cycle"
                      secondary
                      title="Eliminar"
                      onPress={() =>
                        Alert.alert(
                          "Eliminar registro",
                          "¿Eliminar este registro de bienestar?",
                          [
                            { text: "Cancelar", style: "cancel" },
                            {
                              text: "Eliminar",
                              style: "destructive",
                              onPress: () => {
                                setBusy(true);
                                void request(`/cycle/daily-logs/${log.id}`, {
                                  method: "DELETE",
                                })
                                  .then(async () => {
                                    if (selectedLogId === log.id) {
                                      setSelectedLogId(null);
                                      setLogDate(today());
                                    }
                                    await invalidate();
                                  })
                                  .catch((e) => setError(message(e)))
                                  .finally(() => setBusy(false));
                              },
                            },
                          ],
                        )
                      }
                    />
                  </View>
                </View>
              ))
            ) : (
              <Text style={styles.caption}>Aún no hay registros diarios.</Text>
            )}
            {selectedLogId ? (
              <Button
                tone="cycle"
                secondary
                title="Dejar de editar historial"
                onPress={() => {
                  setSelectedLogId(null);
                  setLogDate(today());
                }}
              />
            ) : null}
          </Card>
          <Section tone="cycle" title="Recomendaciones" />
          {recommendations.isPending ? (
            <Loading tone="cycle" />
          ) : recommendations.error ? (
            <ErrorBox
              tone="cycle"
              error={message(recommendations.error)}
              retry={() => void recommendations.refetch()}
            />
          ) : (
            <Card tone="cycle">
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
              <Text style={styles.eyebrow}>RENDIMIENTO</Text>
              {recommendations.data.performance_guidance.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>NUTRICIÓN</Text>
              {recommendations.data.nutrition_guidance.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Text style={styles.eyebrow}>SALUD DE LA ATLETA</Text>
              {recommendations.data.health_guidance.map((item) => (
                <Text key={item} style={styles.body}>
                  • {item}
                </Text>
              ))}
              <Notice tone="cycle">{recommendations.data.notice}</Notice>
            </Card>
          )}
        </>
      )}
      <Button
        tone="cycle"
        title="Eliminar todos mis datos de Cycle"
        secondary
        disabled={busy}
        onPress={eraseData}
      />
      <Button
        tone="cycle"
        title="Volver al perfil"
        secondary
        onPress={() => navigation.goBack()}
      />
    </Screen>
  );
}
