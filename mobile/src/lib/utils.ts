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
  "Cycling high-intensity interval":
    "Intervalo de alta intensidad en bicicleta",
  "Cycling recovery spin": "Pedaleo de recuperación",
  "Cycling cool-down": "Vuelta a la calma en bicicleta",
  "Assisted pull-up": "Dominada asistida",
  "Inverted row": "Remo invertido",
  "Push-up": "Flexión de brazos",
  "Pike push-up": "Flexión en posición de pica",
  "Hollow body hold": "Posición de cuerpo hueco",
  "Calisthenics bodyweight squat": "Sentadilla con peso corporal",
  "Bulgarian split squat": "Sentadilla búlgara",
  "Snatch technique from hang": "Técnica de arrancada desde suspensión",
  "Clean technique from hang": "Técnica de cargada desde suspensión",
  "Jerk footwork drill": "Ejercicio de desplazamiento para jerk",
  "Clean pull": "Tirón de cargada",
  "Front squat": "Sentadilla frontal",
  "Countermovement jump": "Salto con contramovimiento",
  "Medicine ball chest pass": "Lanzamiento frontal de balón medicinal",
  "Broad jump": "Salto horizontal",
  "Kettlebell swing": "Balanceo con pesa rusa",
  "Row ergometer interval": "Intervalo en máquina de remo",
  "Air bike interval": "Intervalo en bicicleta de aire",
  "Farmer carry": "Caminata del granjero",
  "Step-up": "Subida al cajón",
  "Shuttle run intervals": "Intervalos de carrera con cambios de dirección",
  "Mountain climber intervals": "Intervalos de escaladores",
  "Burpee step-back intervals": "Intervalos de burpees con paso atrás",
  "Hybrid strength circuit squat": "Sentadilla de circuito de fuerza híbrido",
  "Hybrid strength circuit row": "Remo de circuito de fuerza híbrido",
  "Hybrid aerobic bike": "Bicicleta aeróbica híbrida",
  "Hybrid run-walk": "Carrera y caminata híbrida",
  "Hybrid bodyweight squat": "Sentadilla híbrida con peso corporal",
  "Hybrid incline push-up": "Flexión inclinada híbrida",
  "Endurance aerobic interval": "Intervalo aeróbico de resistencia",
  "Easy run": "Carrera suave",
  "Hip mobility": "Movilidad de cadera",
  "Shoulder mobility": "Movilidad de hombros",

  "Barbell back squat": "Sentadilla con barra",
  "Barbell bench press": "Press de banca con barra",
  "Conventional deadlift": "Peso muerto convencional",
  "Dumbbell incline press": "Press inclinado con mancuernas",
  "Dumbbell lateral raise": "Elevación lateral con mancuernas",
  "Resistance band row": "Remo con banda elástica",
  "Prone W raise": "Elevación en W boca abajo",
  "Ring row": "Remo en anillas",
  "Parallel bar dip": "Fondos en paralelas",
  "Hanging knee raise": "Elevación de rodillas colgado",
  "Tempo run": "Carrera a ritmo sostenido",
  "Run intervals": "Intervalos de carrera",
  "Long easy run": "Carrera larga suave",
  "Thoracic rotation": "Rotación torácica",
  "Ankle mobility": "Movilidad de tobillo",
  "Hip flexor mobility": "Movilidad de flexores de cadera",
  "Endurance long interval": "Intervalo largo de resistencia",
  "Hybrid mobility flow": "Secuencia de movilidad híbrida",
  "Hybrid conditioning intervals": "Intervalos de acondicionamiento híbrido",
};
export const exerciseDisplayName = (name: string) =>
  exerciseNamesEs[name] || name;

const exerciseInstructionsEs: Record<string, string> = {
  "Goblet squat":
    "Mantén el tronco firme y baja con control hasta una profundidad cómoda.",
  "Romanian deadlift":
    "Lleva la cadera hacia atrás, conserva la espalda neutra y controla el recorrido.",
  "Dumbbell bench press":
    "Baja las mancuernas con control y empuja sin perder la posición de los hombros.",
  "One-arm dumbbell row":
    "Lleva la mancuerna hacia la cadera sin girar el tronco.",
  "Overhead press":
    "Activa el abdomen y empuja sobre la cabeza sin arquear excesivamente la zona lumbar.",
  "Lat pulldown": "Lleva los codos hacia abajo y mantén el torso estable.",
  "Split squat":
    "Mantén una base estable y controla la alineación de rodilla y cadera.",
  "Standing calf raise":
    "Recorre un rango cómodo y baja lentamente los talones.",
  "Incline push-up":
    "Mantén el cuerpo alineado y usa una inclinación que te permita controlar el movimiento.",
  "Glute bridge":
    "Eleva la cadera contrayendo los glúteos, sin arquear la espalda baja.",
  "Bird dog":
    "Extiende el brazo y la pierna contrarios sin girar ni inclinar la pelvis.",
  "Bodyweight squat": "Baja con control y mantén el apoyo estable de los pies.",
  "Seated cable row":
    "Tira de la polea sin impulso y evita encoger los hombros.",
  "Leg press":
    "Mantén la pelvis apoyada, baja solo hasta donde conserves el control y evita bloquear las rodillas con fuerza.",
  "Chest press machine":
    "Ajusta las manijas a la altura media del pecho y empuja sin bloquear bruscamente los codos.",
  "Seated leg curl":
    "Alinea el eje de la máquina con la rodilla y flexiona sin levantar la cadera.",
  "Leg extension":
    "Alinea la rodilla con el eje de la máquina y extiende sin balancear las piernas.",
  "Pec deck":
    "Mantén los codos ligeramente flexionados y junta los brazos sin forzar los hombros.",
  "Shoulder press machine":
    "Ajusta el asiento para iniciar cerca de la altura de los hombros y empuja sin encogerlos.",
  "Seated row machine":
    "Mantén el pecho apoyado si corresponde y lleva los codos atrás sin tirones.",
  "Assisted pull-up machine":
    "Selecciona una asistencia que permita un recorrido completo y controlado, sin balancearte.",
  "Cable triceps pushdown":
    "Mantén los codos cerca del torso y extiende sin inclinar el cuerpo sobre la polea.",
  "Cable biceps curl":
    "Mantén quieta la parte superior de los brazos y flexiona sin balancear el torso.",
  "Cable face pull":
    "Lleva la cuerda hacia la altura de la cara con los codos elevados y movimiento controlado.",
  "Hip abduction machine":
    "Mantén la pelvis estable y separa las rodillas sin rebotes.",
  "Hip adduction machine":
    "Acerca las almohadillas suavemente y regresa sin forzar el rango.",
  "Calf raise machine":
    "Usa un recorrido completo y controlado; pausa arriba sin rebotar.",
  "Back extension machine":
    "Muévete dentro de un rango cómodo y evita hiperextender la zona lumbar.",
  "Cycling aerobic warm-up":
    "Pedalea suave y aumenta la cadencia gradualmente, manteniendo un esfuerzo conversacional.",
  "Cycling endurance interval":
    "Mantén un ritmo estable que te permita hablar; usa RPE 3–4 si no conoces tus zonas.",
  "Cycling tempo interval":
    "Sostén un esfuerzo exigente pero controlado, aproximadamente RPE 6; no supongas tu FTP.",
  "Cycling high-intensity interval":
    "Trabaja fuerte pero de forma repetible (RPE 8); termina si cae la técnica o la potencia.",
  "Cycling recovery spin":
    "Pedalea muy suave (RPE 1–2), con respiración relajada.",
  "Cycling cool-down":
    "Reduce la resistencia y la cadencia poco a poco hasta terminar suave.",
  "Assisted pull-up":
    "Usa asistencia suficiente para completar el recorrido sin balancearte.",
  "Inverted row":
    "Mantén el cuerpo alineado y ajusta la altura de la barra para regular la dificultad.",
  "Push-up":
    "Adapta el ejercicio con inclinación o apoyo de rodillas y conserva el cuerpo alineado.",
  "Pike push-up":
    "Usa un rango sin dolor y aumenta gradualmente la carga sobre los hombros.",
  "Hollow body hold":
    "Mantén controlada la zona lumbar; flexiona las rodillas para facilitar la posición.",
  "Calisthenics bodyweight squat":
    "Baja con control y mantén un apoyo estable de los pies.",
  "Bulgarian split squat":
    "Usa apoyo si lo necesitas y realiza repeticiones fluidas.",
  "Snatch technique from hang":
    "Usa una carga ligera y prioriza la trayectoria de la barra, el equilibrio y la recepción.",
  "Clean technique from hang":
    "Mantén una carga submáxima y recibe con postura estable; detente si falla la técnica.",
  "Jerk footwork drill":
    "Practica los pasos y una recepción estable con un palo o una barra ligera.",
  "Clean pull":
    "Acelera al extender la cadera y las rodillas, manteniendo la barra cerca y el equilibrio.",
  "Front squat": "Conserva una posición firme de rack y baja con control.",
  "Countermovement jump":
    "Salta con intención máxima y detente si disminuye la altura o la calidad del aterrizaje.",
  "Medicine ball chest pass":
    "Usa un balón ligero, lanza con intención y recupera por completo entre repeticiones.",
  "Broad jump":
    "Aterriza suavemente y con control; usa pocas repeticiones y recuperación suficiente.",
  "Kettlebell swing":
    "Impulsa desde la cadera; no conviertas el balanceo en una sentadilla ni arquees la zona lumbar.",
  "Row ergometer interval":
    "Mantén esfuerzos repetibles con RPE 6–7 y conserva la técnica de palada.",
  "Air bike interval":
    "Mantén un esfuerzo que puedas repetir; ajusta primero la duración antes que la intensidad.",
  "Farmer carry":
    "Camina erguido, con pasos estables y una carga que no altere tu postura.",
  "Step-up": "Elige una altura estable y controla también la bajada.",
  "Hybrid strength circuit squat":
    "Realiza las repeticiones de fuerza con control antes del bloque aeróbico.",
  "Hybrid strength circuit row":
    "Controla cada repetición; no conviertas el ejercicio de fuerza en una carrera.",
  "Hybrid aerobic bike":
    "Mantén una intensidad conversacional y registra la carga aeróbica por separado.",
  "Hybrid run-walk":
    "Alterna carrera suave y caminata, manteniendo un esfuerzo conversacional.",
  "Shuttle run intervals":
    "Haz recorridos cortos y controlados con recuperación caminando; no uses sprints máximos por defecto.",
  "Mountain climber intervals":
    "Mantén un ritmo repetible y el tronco estable; reduce la velocidad antes de perder la alineación.",
  "Burpee step-back intervals":
    "Da un paso atrás en lugar de saltar para reducir el impacto; controla la respiración y las transiciones.",
  "Hybrid bodyweight squat":
    "Realiza sentadillas controladas antes del bloque aeróbico suave.",
  "Hybrid incline push-up":
    "Usa una inclinación estable y termina cada serie con repeticiones en reserva.",
  "Endurance aerobic interval":
    "Camina a paso vivo o alterna caminata y carrera suave a un ritmo que permita conversar; aumenta la duración gradualmente.",
  "Easy run":
    "Corre a un ritmo cómodo que te permita hablar; intercala caminata cuando lo necesites.",
  "Hip mobility":
    "Mueve la cadera lentamente dentro de un rango cómodo y sin dolor.",
  "Shoulder mobility":
    "Realiza movimientos controlados de hombros sin forzar el rango.",

  "Barbell back squat":
    "Activa el tronco, mantén la barra equilibrada sobre el mediopié y baja con control.",
  "Barbell bench press":
    "Estabiliza las escápulas, baja la barra con control y empuja sin rebotar.",
  "Conventional deadlift":
    "Activa el tronco antes de levantar, mantén la barra cerca y extiende cadera y rodillas de forma coordinada.",
  "Dumbbell incline press":
    "Usa una inclinación moderada, baja las mancuernas con control y mantén las muñecas alineadas.",
  "Dumbbell lateral raise":
    "Eleva las mancuernas hasta una altura cómoda sin balancearte ni encoger los hombros.",
  "Resistance band row":
    "Ancla la banda de forma segura, lleva los codos atrás y mantén el torso quieto.",
  "Prone W raise":
    "Acuéstate boca abajo, forma una W con los brazos y elévalos suavemente con el cuello relajado.",
  "Ring row":
    "Mantén el cuerpo alineado, acerca el pecho a las anillas y ajusta el ángulo para regular la dificultad.",
  "Parallel bar dip":
    "Usa asistencia si la necesitas, mantén los hombros cómodos y baja solo con control.",
  "Hanging knee raise":
    "Cuélgate con control, eleva las rodillas sin balancearte y baja lentamente.",
  "Tempo run":
    "Corre a un ritmo exigente pero controlado; deberías poder hablar solo en frases cortas.",
  "Run intervals":
    "Alterna tramos rápidos controlados con recuperación suave; detén la parte rápida si se deteriora la técnica.",
  "Long easy run":
    "Mantén un ritmo conversacional y aumenta el tiempo total gradualmente; camina si lo necesitas.",
  "Thoracic rotation":
    "Rota suavemente la parte alta de la espalda, mantén estable la pelvis y evita el dolor.",
  "Ankle mobility":
    "Lleva la rodilla hacia delante sobre el pie sin despegar el talón ni provocar dolor.",
  "Hip flexor mobility":
    "Adopta una posición estable de media rodilla, avanza suavemente y evita arquear la espalda baja.",
  "Endurance long interval":
    "Elige caminata rápida o carrera-caminata suave a ritmo conversacional y aumenta la duración poco a poco.",
};
export const exerciseDisplayInstructions = (
  name: string,
  instructions?: string | null,
) => (instructions ? exerciseInstructionsEs[name] || instructions : null);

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
