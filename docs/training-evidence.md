# KenFit training engine: evidence and implementation boundaries

Updated: 2026-12-15

This document records the high-level evidence used by the training and female-athlete
wellbeing features. It distinguishes published recommendations from current product
capabilities. It is not a clinical protocol.

## 1. Evidence hierarchy

### General resistance training

**ACSM Position Stand (2026)** — *Resistance Training Prescription for Muscle Function,
Hypertrophy, and Physical Performance in Healthy Adults: An Overview of Reviews*.
This umbrella review synthesizes 137 systematic reviews and more than 30,000
participants. It reports:
- Strength is enhanced by heavier loads (at least 80% 1RM), full range of motion,
  2–3 sets, placing the lift early in the session, and at least two sessions weekly.
- Hypertrophy benefits from higher weekly set volume (dose-response; at least
  10 sets/week was a favorable finding).
- Power benefits from moderate loads (30–70% 1RM), low-to-moderate volume, and
  fast concentric intent.
- Resistance training improves strength, hypertrophy, power and muscular endurance.
- Several popular variables, including training to momentary failure and periodization,
  did not consistently change outcomes across the reviewed evidence.

Sources:
- PubMed: https://pubmed.ncbi.nlm.nih.gov/41843416/
- Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823/

Implementation note: these are population-level findings, not hard-coded rules for
every individual. KenFit must account for training age, exercise selection, equipment,
goal, ability, recovery and the actual exercise catalogue. In particular, a bodyweight
exercise must not be assigned a fictitious percentage of 1RM.

### Female-athlete programming and lifecycle

**NSCA Position Statement on Strength and Conditioning of Female Athletes, Part II
(2026)** — *Training Adaptations and Program Design*. It states that core strength and
conditioning principles (including progressive overload) remain relevant across
humans, while examining female-specific physiology and the design/delivery of programs.
It also cautions against attributing limits in female athletes' potential to biology when
access, consistency, resourcing and delivery may be the actual barriers.

Source:
- PubMed: https://pubmed.ncbi.nlm.nih.gov/42283375/

**NSCA Position Statement, Part I (2026)** — *Lifespan, Injury, and Health Considerations*.
It covers development, injury prevention, pregnancy/postpartum, perimenopause and
menopause. It discusses the importance of individualized training and neuromuscular
strength/biomechanical strategies for relevant injury prevention.

Sources:
- PubMed: https://pubmed.ncbi.nlm.nih.gov/42383448/
- NSCA PDF: https://www.nsca.com/globalassets/about/position-statements/national-strength-and-conditioning-association-position-statement-on-strength-and-conditioning-of-female-athletes.-part-i.pdf

Implementation note: KenFit does not apply lower default loads, fewer sets or reduced
intensity simply because a profile is female. Pregnancy/postpartum and menopause are
not interchangeable states; dedicated safe workflows are future work and must not be
simulated by the generic starter generator.

### Menstrual cycle and performance

**Consensus Statements — Optimizing Performance of the Elite Athlete (2025)**:
- Current menstrual-cycle tracking apps used to determine phases for training,
  performance or nutrition decisions are not evidence-based.
- High-quality evidence is insufficient to support universal phase-based rules for
  training adaptations, performance, nutrition or injury risk.
- Some athletes do experience symptoms that affect training, fueling, recovery or
  performance; an individual approach and communication with qualified professionals
  are recommended.
- The consensus also highlights iron-deficiency risk factors in female athletes,
  including heavy menstrual bleeding, restricted/vegan diets and high training volume.

Sources:
- Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC12334928/
- Publisher: https://onlinelibrary.wiley.com/doi/10.1111/sms.70112

Implementation note: KenFit may show a calendar estimate for menstrual tracking, but
that estimate is never an input to training adaptation. Cycle recommendations are
instead based on recent self-reported readiness, energy, sleep, stress, recovery, pain
and symptom impact. A stale wellness log (older than two days) is not used to change
the current recommendation. No workout or nutrition target is automatically modified.

### Low energy availability, REDs and the Female Athlete Triad

**IOC Consensus Statement on Relative Energy Deficiency in Sport (2023)**:
problematic low energy availability can impair physiological and psychological
functioning in female and male athletes, including reproductive function,
musculoskeletal health, immunity, cardiovascular/hematological health and performance.

Source:
- British Journal of Sports Medicine: https://bjsm.bmj.com/content/57/17/1073

**Female Athlete Triad Coalition Consensus Update (2025), Parts 1 and 2**:
the updated model connects energy status, reproductive function and bone health.
The authors emphasize individual variability, clinical assessment and multidisciplinary
care. The updated evidence does not support using one universal energy-availability
threshold as a stand-alone screening or diagnostic rule.

Sources:
- Part 1: https://pmc.ncbi.nlm.nih.gov/articles/PMC12982264/
- Part 2: https://pmc.ncbi.nlm.nih.gov/articles/PMC12982345/

Implementation note: KenFit provides educational warning signs and referral prompts
only. It does not diagnose REDs, the Triad, anemia, eating disorders or bone conditions;
it does not calculate a clinical risk score or issue supplement doses. Persistent
fatigue, declining performance, menstrual disturbance, bone-stress injury or concern
about underfueling warrants evaluation by appropriate sports-health professionals.

## 2. Current implementation

- `engine/workout_generator.py`: conservative starter templates for strength, running
  and mobility only. Intensity and progression values respect the existing schema
  limits; longer coaching cues are stored in notes.
- `engine/progression.py`: advisory resistance-load review only when all prescribed
  sets/reps are complete, effort is recorded and external load is explicitly prescribed.
- `engine/cycle_estimation.py`: calendar estimate only; it does not establish ovulation
  or hormone concentrations.
- `engine/cycle_adaptation.py`: symptom/readiness-led flexibility; no phase-based
  automatic change.
- `engine/female_athlete.py`: educational guidance for training, cycle context, fueling,
  iron, bone health, injury prevention and lifecycle considerations.
- `GET /recommendations/female-athlete`: authenticated guidance endpoint, independent
  of whether menstrual tracking is enabled.
- Cycle mobile screen: records energy, pain, symptom impact, training readiness, sleep,
  stress and recovery; displays performance, nutrition and health guidance.

## 3. Important capability gaps

The database catalog currently has 11 discipline codes, but automatic starter plan
generation only supports `strength`, `running` and `mobility`. The other codes
(`cycling`, `calisthenics`, `weightlifting`, `power`, `endurance`,
`conditioning`, `hybrid`) are not complete program generators. They need appropriate
exercise catalogues, modality-specific prescription structures, progression rules,
tests and mobile flows.

The current demo strength catalogue is too small and incompletely classified to claim
balanced hypertrophy programming or reliable weekly volume per muscle group. Before
such claims, populate validated primary/secondary muscle relationships and movement
patterns, expand pulling/hinging/unilateral/loaded exercise coverage, then calculate
weekly volume and frequency from the actual plan.

Further dedicated work is required for:
- pregnancy and postpartum programming/return to exercise;
- perimenopause and postmenopause support;
- hormonal contraception and non-regular cycles;
- validated clinical screening and referral workflows for REDs/Triad;
- iron laboratory data interpretation;
- injury-specific return-to-play and rehabilitation.

Do not use generic AI or calendar heuristics as a replacement for these specialist
workflows.
