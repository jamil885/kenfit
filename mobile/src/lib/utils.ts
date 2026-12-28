const exerciseNamesEs: Record<string, string> = {
  "Goblet squat": "Sentadilla tipo copa",
  "Romanian deadlift": "Peso muerto rumano",
  "Dumbbell bench press": "Press de banca con mancuernas",
  "One-arm dumbbell row": "Remo con mancuerna a una mano",
  "Overhead press": "Press militar",
  "Lat pulldown": "Jalón al pecho",
  "Split squat": "Sentadilla dividida",
  "Standing calf raise": "Elevación de talones de pie",
  "Incline push-up": "Flexión inclinada",
  "Glute bridge": "Puente de glúteos",
  "Bird dog": "Extensión alternada de brazo y pierna",
  "Bodyweight squat": "Sentadilla con peso corporal",
  "Seated cable row": "Remo sentado en polea",
  "Leg press": "Prensa de piernas",
  "Chest press machine": "Press de pecho en máquina",
  "Seated leg curl": "Curl femoral sentado",
  "Leg extension": "Extensión de piernas",
  "Pec deck": "Aperturas en máquina",
  "Shoulder press machine": "Press de hombros en máquina",
  "Seated row machine": "Remo sentado en máquina",
  "Assisted pull-up machine": "Dominada asistida en máquina",
  "Cable triceps pushdown": "Extensión de tríceps en polea",
  "Cable biceps curl": "Curl de bíceps en polea",
  "Cable face pull": "Jalón a la cara en polea",
  "Hip abduction machine": "Abducción de cadera en máquina",
  "Hip adduction machine": "Aducción de cadera en máquina",
  "Calf raise machine": "Elevación de talones en máquina",
  "Back extension machine": "Extensión lumbar en máquina",
  "Cycling aerobic warm-up": "Calentamiento aeróbico en bicicleta",
  "Cycling endurance interval": "Intervalo de resistencia en bicicleta",
  "Cycling tempo interval": "Intervalo de ritmo sostenido en bicicleta",
  "Cycling high-intensity interval": "Intervalo de alta intensidad en bicicleta",
  "Cycling recovery spin": "Pedaleo de recuperación",
  "Cycling cool-down": "Vuelta a la calma en bicicleta",
  "Assisted pull-up": "Dominada asistida",
  "Inverted row": "Remo invertido",
  "Push-up": "Flexión de brazos",
  "Pike push-up": "Flexión en posición de pica",
  "Hollow body hold": "Posición de cuerpo hueco",
  "Calisthenics bodyweight squat": "Sentadilla con peso corporal",
  "Bulgarian split squat": "Sentadilla búlgara",
  "Snatch technique from hang":
    "Técnica de arrancada desde suspensión",
  "Clean technique from hang": "Técnica de cargada desde suspensión",
  "Jerk footwork drill": "Ejercicio de desplazamiento para jerk",
  "Clean pull": "Tirón de cargada",
  "Front squat": "Sentadilla frontal",
  "Countermovement jump": "Salto con contramovimiento",
  "Medicine ball chest pass":
    "Lanzamiento frontal de balón medicinal",
  "Broad jump": "Salto horizontal",
  "Kettlebell swing": "Balanceo con pesa rusa",
  "Row ergometer interval": "Intervalo en máquina de remo",
  "Air bike interval": "Intervalo en bicicleta de aire",
  "Farmer carry": "Caminata del granjero",
  "Step-up": "Subida al cajón",
  "Shuttle run intervals":
    "Intervalos de carrera con cambios de dirección",
  "Mountain climber intervals": "Intervalos de escaladores",
  "Burpee step-back intervals":
    "Intervalos de burpees con paso atrás",
  "Hybrid strength circuit squat":
    "Sentadilla de circuito de fuerza híbrido",
  "Hybrid strength circuit row":
    "Remo de circuito de fuerza híbrido",
  "Hybrid aerobic bike": "Bicicleta aeróbica híbrida",
  "Hybrid run-walk": "Carrera y caminata híbrida",
  "Hybrid bodyweight squat": "Sentadilla híbrida con peso corporal",
  "Hybrid incline push-up": "Flexión inclinada híbrida",
  "Endurance aerobic interval": "Intervalo aeróbico de resistencia",
  "Easy run": "Carrera suave",
  "Hip mobility": "Movilidad de cadera",
  "Shoulder mobility": "Movilidad de hombros",
};
export const exerciseDisplayName = (name: string) =>
  exerciseNamesEs[name] || name;
export const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
export const dayLabels = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];
export const goalLabels: Record<string, string> = {
  general_fitness: "Bienestar general",
  muscle_gain: "Ganar músculo",
  fat_loss: "Perder grasa",
  strength: "Ganar fuerza",
  endurance: "Resistencia",
};
export const disciplineLabels: Record<string, string> = {
  strength: "Fuerza",
  running: "Running",
  mobility: "Movilidad",
  hybrid: "Híbrido",
  hypertrophy: "Hipertrofia",
  cycling: "Ciclismo",
  calisthenics: "Calistenia",
  weightlifting: "Halterofilia",
  power: "Potencia",
  conditioning: "Acondicionamiento",
  endurance: "Resistencia",
};
export const mealLabels: Record<string, string> = {
  breakfast: "Desayuno",
  lunch: "Almuerzo",
  dinner: "Cena",
  snack: "Snack",
};
export const displayDate = (s: string) =>
  new Date(s + "T12:00:00").toLocaleDateString("es-PA", {
    day: "numeric",
    month: "short",
  });
export const format = (n: number | null | undefined, digits = 0) =>
  n == null
    ? "—"
    : n.toLocaleString("es-PA", { maximumFractionDigits: digits });
export const numeric = (
  s: string,
  label: string,
  min: number,
  max: number,
  integer = false,
) => {
  const value = Number(s.replace(",", "."));
  if (
    !s.trim() ||
    !Number.isFinite(value) ||
    value < min ||
    value > max ||
    (integer && !Number.isInteger(value))
  )
    throw new Error(
      `${label}: ingresa ${integer ? "un número entero" : "un valor"} entre ${min} y ${max}.`,
    );
  return value;
};
export const optionalNumber = (
  s: string,
  label: string,
  min: number,
  max: number,
  integer = false,
) => (s.trim() ? numeric(s, label, min, max, integer) : undefined);
export const validDate = (s: string, birth = false) => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s))
    throw new Error("Usa una fecha con formato AAAA-MM-DD.");
  const d = new Date(s + "T12:00:00");
  if (
    Number.isNaN(d.getTime()) ||
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}` !==
      s
  )
    throw new Error("La fecha no es válida.");
  if (s > today() || (birth && s === today()))
    throw new Error("La fecha debe estar en el pasado.");
  return s;
};
export const message = (error: unknown) =>
  error instanceof Error
    ? error.message
    : "Ocurrió un error. Inténtalo de nuevo.";
