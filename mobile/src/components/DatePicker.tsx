import { useMemo, useState } from "react";
import { Modal, Pressable, Text, View } from "react-native";
import { colors as c } from "../theme";
import { styles } from "./ui";

type Props = {
  label: string;
  value: string;
  onChange: (value: string) => void;
  maximumDate?: Date;
};

const iso = (date: Date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
};

export function DatePicker({
  label,
  value,
  onChange,
  maximumDate = new Date(),
}: Props) {
  const initial = value ? new Date(`${value}T12:00:00`) : maximumDate;
  const [visible, setVisible] = useState(false);
  const [month, setMonth] = useState(
    new Date(initial.getFullYear(), initial.getMonth(), 1),
  );
  const cells = useMemo(() => {
    const first = new Date(
      month.getFullYear(),
      month.getMonth(),
      1,
    ).getDay();
    const count = new Date(
      month.getFullYear(),
      month.getMonth() + 1,
      0,
    ).getDate();
    return [
      ...Array(first).fill(null),
      ...Array.from({ length: count }, (_, i) => i + 1),
    ];
  }, [month]);
  const selected = value ? new Date(`${value}T12:00:00`) : null;
  const title = selected
    ? selected.toLocaleDateString("es-PA", {
        day: "numeric",
        month: "long",
        year: "numeric",
      })
    : "Seleccionar fecha";
  const monthTitle = month.toLocaleDateString("es-PA", {
    month: "long",
    year: "numeric",
  });
  const max = iso(maximumDate);
  const atMaximumMonth =
    month.getFullYear() === maximumDate.getFullYear() &&
    month.getMonth() === maximumDate.getMonth();

  return (
    <View style={{ gap: 8, marginBottom: 16 }}>
      <Text style={styles.label}>{label}</Text>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={label + ": " + title}
        onPress={() => setVisible(true)}
        style={[styles.input, { justifyContent: "center" }]}
      >
        <Text style={{ color: value ? c.text : c.muted }}>{title}</Text>
      </Pressable>
      <Modal
        visible={visible}
        transparent
        animationType="fade"
        onRequestClose={() => setVisible(false)}
      >
        <View
          style={{
            flex: 1,
            backgroundColor: "#00000099",
            justifyContent: "center",
            padding: 20,
          }}
        >
          <View
            style={{
              backgroundColor: c.surface,
              borderColor: c.border,
              borderWidth: 1,
              borderRadius: 18,
              padding: 18,
            }}
          >
            <Text
              style={[
                styles.cardTitle,
                { textAlign: "center", textTransform: "capitalize" },
              ]}
            >
              {monthTitle}
            </Text>
            <View
              style={{
                flexDirection: "row",
                justifyContent: "space-between",
                marginVertical: 12,
              }}
            >
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Mes anterior"
                onPress={() =>
                  setMonth(
                    new Date(month.getFullYear(), month.getMonth() - 1, 1),
                  )
                }
              >
                <Text style={{ color: c.accent, padding: 8 }}>
                  ‹ Anterior
                </Text>
              </Pressable>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Mes siguiente"
                onPress={() =>
                  setMonth(
                    new Date(month.getFullYear(), month.getMonth() + 1, 1),
                  )
                }
                disabled={atMaximumMonth}
              >
                <Text
                  style={{
                    color: c.accent,
                    padding: 8,
                    opacity: atMaximumMonth ? 0.35 : 1,
                  }}
                >
                  Siguiente ›
                </Text>
              </Pressable>
            </View>
            <View
              style={{
                flexDirection: "row",
                justifyContent: "space-around",
                marginBottom: 8,
              }}
            >
              {["D", "L", "M", "X", "J", "V", "S"].map((day, i) => (
                <Text
                  key={i}
                  style={{
                    color: c.muted,
                    width: "13%",
                    textAlign: "center",
                    fontWeight: "700",
                  }}
                >
                  {day}
                </Text>
              ))}
            </View>
            <View style={{ flexDirection: "row", flexWrap: "wrap" }}>
              {cells.map((day, index) => {
                if (day === null) {
                  return (
                    <View
                      key={"blank-" + index}
                      style={{ width: "14.28%", height: 42 }}
                    />
                  );
                }
                const date = new Date(
                  month.getFullYear(),
                  month.getMonth(),
                  day,
                );
                const key = iso(date);
                const disabled = key > max;
                const active = key === value;
                return (
                  <Pressable
                    key={key}
                    accessibilityRole="button"
                    accessibilityState={{ selected: active, disabled }}
                    disabled={disabled}
                    onPress={() => {
                      onChange(key);
                      setVisible(false);
                    }}
                    style={{
                      width: "14.28%",
                      height: 42,
                      alignItems: "center",
                      justifyContent: "center",
                      borderRadius: 10,
                      backgroundColor: active ? c.accent : "transparent",
                      opacity: disabled ? 0.25 : 1,
                    }}
                  >
                    <Text
                      style={{
                        color: active ? c.accentDark : c.text,
                        fontWeight: active ? "800" : "500",
                      }}
                    >
                      {day}
                    </Text>
                  </Pressable>
                );
              })}
            </View>
            <Pressable
              accessibilityRole="button"
              onPress={() => setVisible(false)}
              style={{ alignItems: "center", padding: 12, marginTop: 8 }}
            >
              <Text style={{ color: c.accent, fontWeight: "700" }}>
                Cancelar
              </Text>
            </Pressable>
          </View>
        </View>
      </Modal>
    </View>
  );
}
