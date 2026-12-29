import { useCallback, useEffect, useState } from "react";
import { AppState } from "react-native";
import * as SecureStore from "expo-secure-store";

type WorkoutTimers = {
  start: number | null;
  restUntil: number | null;
  exerciseTimerUntil: number | null;
};

export function useWorkoutTimers(workoutId: number) {
  const storageKey = `kenfit:workout-timers:${workoutId}`;
  const [start, setStart] = useState<number | null>(null);
  const [clock, setClock] = useState(Date.now());
  const [restUntil, setRestUntil] = useState<number | null>(null);
  const [exerciseTimerUntil, setExerciseTimerUntil] = useState<number | null>(
    null,
  );
  const [hydrated, setHydrated] = useState(false);
  const [expiredTimers, setExpiredTimers] = useState<
    Array<"rest" | "exercise">
  >([]);
  const clearExpiredTimers = useCallback(() => setExpiredTimers([]), []);

  useEffect(() => {
    let active = true;
    SecureStore.getItemAsync(storageKey)
      .then((raw) => {
        if (!active) return;
        if (raw) {
          try {
            const stored = JSON.parse(raw) as Partial<WorkoutTimers>;
            setStart(
              typeof stored.start === "number" && Number.isFinite(stored.start)
                ? stored.start
                : null,
            );
            setRestUntil(
              typeof stored.restUntil === "number" &&
                Number.isFinite(stored.restUntil)
                ? stored.restUntil
                : null,
            );
            setExerciseTimerUntil(
              typeof stored.exerciseTimerUntil === "number" &&
                Number.isFinite(stored.exerciseTimerUntil)
                ? stored.exerciseTimerUntil
                : null,
            );
          } catch {
            void SecureStore.deleteItemAsync(storageKey);
          }
        }
        setClock(Date.now());
        setHydrated(true);
      })
      .catch(() => {
        if (active) setHydrated(true);
      });
    return () => {
      active = false;
    };
  }, [storageKey]);

  useEffect(() => {
    if (!hydrated) return;
    const timers: WorkoutTimers = { start, restUntil, exerciseTimerUntil };
    if (start === null && restUntil === null && exerciseTimerUntil === null) {
      void SecureStore.deleteItemAsync(storageKey).catch(() => {});
      return;
    }
    void SecureStore.setItemAsync(storageKey, JSON.stringify(timers)).catch(
      () => {},
    );
  }, [hydrated, storageKey, start, restUntil, exerciseTimerUntil]);

  useEffect(() => {
    const subscription = AppState.addEventListener("change", (state) => {
      if (state !== "active") return;
      const now = Date.now();
      setClock(now);
      const expired: Array<"rest" | "exercise"> = [];
      if (restUntil !== null && now >= restUntil) {
        setRestUntil(null);
        expired.push("rest");
      }
      if (exerciseTimerUntil !== null && now >= exerciseTimerUntil) {
        setExerciseTimerUntil(null);
        expired.push("exercise");
      }
      if (expired.length)
        setExpiredTimers((current) => [...new Set([...current, ...expired])]);
    });
    return () => subscription.remove();
  }, [restUntil, exerciseTimerUntil]);

  useEffect(() => {
    if (start === null && restUntil === null && exerciseTimerUntil === null) {
      return;
    }
    const timer = setInterval(() => {
      const now = Date.now();
      setClock(now);
      const expired: Array<"rest" | "exercise"> = [];
      if (restUntil !== null && now >= restUntil) {
        setRestUntil(null);
        expired.push("rest");
      }
      if (exerciseTimerUntil !== null && now >= exerciseTimerUntil) {
        setExerciseTimerUntil(null);
        expired.push("exercise");
      }
      if (expired.length)
        setExpiredTimers((current) => [...new Set([...current, ...expired])]);
    }, 250);
    return () => clearInterval(timer);
  }, [start, restUntil, exerciseTimerUntil]);

  return {
    start,
    setStart,
    clock,
    setClock,
    restUntil,
    setRestUntil,
    exerciseTimerUntil,
    setExerciseTimerUntil,
    expiredTimers,
    clearExpiredTimers,
  };
}
