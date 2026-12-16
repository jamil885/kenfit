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


## 4. Expanded multi-discipline implementation (December 2026)

### 1. Exercise catalogue and classification
- engine/advanced_training.py contains 49 curated seed entries covering resistance strength, cycling, calisthenics, Olympic weightlifting, power, conditioning, hybrid and general endurance. Existing running and mobility entries remain available.
- Exercises are classified with discipline, equipment, difficulty, exercise type and modality/movement-pattern labels. Muscle attribution uses the normalized ExerciseMuscle relation with primary and secondary roles.
- app/seed.py creates missing platform exercises, updates the classification of matching platform exercises, and idempotently attaches muscle-group roles.
- This is a starter catalogue, not a substitute for expert review of every exercise, coaching video, contraindication or equipment variation. User-created exercises remain user-owned and are not silently overwritten.

### 2. Weekly muscle-group volume
- GET /training-plans/{id}/weekly-volume?week=N reports direct sets, a weighted estimate and frequency by muscle group from the actual scheduled workouts.
- Counting convention: primary muscle = 1.0 set; secondary muscle = 0.5 set. Aerobic work is excluded from resistance-set totals.
- This is a transparent bookkeeping heuristic, not a validated physiological dose. It does not model range of motion, effort/RIR, technique, muscle length, exercise-specific stimulus, fatigue or individual response. It must not be marketed as a clinical threshold or a guaranteed hypertrophy dose.

### 3. Weekly periodization
- Plan generation now creates distinct workout records for each plan week instead of pointing every week to the same static workout IDs.
- The explainable wave uses base/build and deload/taper phases, with conservative changes to sets or duration. The final week is a deload for strength-oriented templates and a taper for cycling/running.
- The model uses RPE and talk-test language. It does not infer 1RM, FTP, lactate threshold or heart-rate zones when the user has not supplied valid individual test data.
- ACSM's 2026 overview found periodization did not consistently change outcomes across the reviewed resistance-training evidence. KenFit uses a weekly structure to manage and communicate training exposure, not because periodization is universally superior.

### 4. Cycling generator
- The cycling generator separates warm-up, aerobic endurance, tempo, high-intensity intervals, recovery spin and cool-down into different prescribed segments.
- Beginner sessions avoid the high-intensity interval template. The interval structure scales sets/duration by plan week and uses RPE/talk-test targets.
- FTP- or HR-zone prescriptions require individual testing and are not fabricated. The cycling systematic review found several periodization/intensity-distribution approaches in trained cyclists and no evidence favoring one universal model.

### 5. Calisthenics and weightlifting
- Calisthenics templates provide explicit progression cues for leverage, assistance, range, repetitions and hold duration rather than treating external load as mandatory. Athlete-specific progression state is not yet persisted.
- Weightlifting templates separate snatch, clean, jerk-footwork and pull/squat support work. They prioritize technical quality, submaximal RPE and stopping when bar path, receiving position or balance degrades. There is no automatic max testing or percentage-of-1RM estimate.

### 6. Power and conditioning
- Power sessions use low repetition counts, longer rests and explicit quality-based stopping cues for jumps and ballistic work.
- Conditioning uses repeatable intervals and recovery periods rather than defaulting to all-out efforts.
- ACSM 2026 supports power training with moderate resistance loads, low-to-moderate volume and fast concentric intent; the app does not assign percentages of 1RM to bodyweight jumps.

### 7. Hybrid training
- Hybrid plans combine resistance and aerobic elements but preserve their separate prescriptions and logs.
- Strength and aerobic prescriptions remain separate, with a coaching cue not to increase both in the same week. Automatic interference management is not yet implemented.
- This is a general starter, not an event-specific HYROX, triathlon or tactical-athlete program. Concurrent-training evidence is heterogeneous; session order and interference should not be reduced to one universal rule.

### 8. Advanced performance tracking
- Workout logs now accept optional session RPE, average/maximum heart rate, average/normalized power, cadence and elevation gain, in addition to duration, distance, repetitions, load and set-level RPE.
- GET /progress/performance?days=90 returns descriptive averages from completed sessions. The mobile workout screen captures these values and the progress screen displays the summary.
- Metrics are user/device-entered. The app does not calculate FTP, VO2max, training zones, calorie expenditure or medical status from incomplete data.

### 9. Pregnancy, postpartum and menopause modules
- GET /recommendations/life-stage?stage=pregnancy|postpartum|perimenopause|menopause provides separate educational guidance and safety boundaries. The mobile Training screen exposes the four stages for female profiles.
- Pregnancy guidance follows ACOG/WHO principles: activity is generally encouraged in uncomplicated pregnancies, with individual obstetric review and stop/referral warnings.
- Postpartum guidance is gradual and symptom-led. It considers healing, bleeding, pelvic-floor symptoms, pain, sleep, mental health, lactation and prior training; time since delivery alone does not clear return to running or high impact.
- Menopause guidance prioritizes individualized strength/aerobic activity and bone-health awareness. KenFit does not diagnose osteoporosis or prescribe hormone therapy.
- These endpoints do not generate or clear a clinical training plan. Complications, red-flag symptoms, pelvic-floor symptoms or return-to-high-impact decisions require qualified clinical assessment.

## 5. Additional evidence used for the expanded work

- ACSM 2026 resistance-training Position Stand / umbrella review (137 systematic reviews; >30,000 participants): https://pubmed.ncbi.nlm.nih.gov/41843416/ . Used for strength, hypertrophy, power, exercise modality and limits on universal periodization claims.
- Cycling periodization systematic review (Galán-Rioja et al., 2023): https://pubmed.ncbi.nlm.nih.gov/36640771/ . Seven studies; multiple TID/periodization approaches; no single model established as universally superior.
- Concurrent strength/endurance training systematic review and meta-analysis (2023; 59 studies, 1,346 participants): https://pubmed.ncbi.nlm.nih.gov/37847373/ . Used to avoid simplistic claims about universal interference or sex-specific rules.
- ACOG Committee Opinion 804 (2020), Physical Activity and Exercise During Pregnancy and the Postpartum Period: https://pubmed.ncbi.nlm.nih.gov/32217980/ . Clinical guidance for pregnancy/postpartum activity and contraindication-aware modification.
- WHO Guidelines on Physical Activity and Sedentary Behaviour (2020): https://www.who.int/publications/i/item/9789240015128 . Public-health baseline including pregnant and postpartum populations.
- 2025 Canadian postpartum physical-activity guideline (BJSM): https://bjsm.bmj.com/content/59/8/515 . Recommends gradual, individualized, symptom-based progression and pelvic-floor training; it is not a return-to-sport clearance algorithm.
- Postpartum return-to-running Delphi consensus (BJSM, 2024): https://bjsm.bmj.com/content/early/2024/01/08/bjsports-2023-107490 . Supports individualized progression, walk-run exposure, strength and monitoring of pelvic symptoms, sleep and energy availability; acknowledges evidence gaps.
- Resistance training effects on healthy postmenopausal women: systematic review and meta-analysis (2024): https://pubmed.ncbi.nlm.nih.gov/38353251/ . Used as supportive, population-specific evidence while noting only 12 studies and uncertainty around bone-density effects.
- North American Menopause Society 2022 hormone-therapy Position Statement: https://pubmed.ncbi.nlm.nih.gov/35797481/ . Used only to define the clinical boundary: hormone therapy is an individualized medical decision, not an app recommendation.
- IOC REDs consensus (2023): https://bjsm.bmj.com/content/57/17/1073 . Supports referral boundaries for problematic low energy availability and the fact that REDs affects athletes of all sexes.
- 2025 Female Athlete Triad Coalition consensus update, Part 2: https://pmc.ncbi.nlm.nih.gov/articles/PMC12982345/ . Supports clinical screening, multidisciplinary assessment and return-to-play boundaries.

## 6. Remaining limitations and release conditions

1. The 49-entry catalogue is substantially broader, but it is still a starter set. It does not yet include a comprehensive video library, validated equipment substitutions, exercise contraindication tags, sport-specific competition calendars or coach-reviewed progressions for every athlete level.
2. The weighted muscle-volume estimate is a transparent heuristic. It must be validated against coaching review before being used for automated hypertrophy optimization.
3. The current periodization is a rule-based starter wave, not a tested individualized mesocycle. It does not use velocity-based training, athlete-specific thresholds, HRV or longitudinal fatigue models.
4. Cycling requires real device integration and athlete-specific FTP/threshold testing for precise zones. Power values manually entered by users are not validated.
5. Weightlifting requires technical assessment and coaching supervision for complex lifts. KenFit must not promote maximal attempts or high-risk technical progressions to novices.
6. Pregnancy, postpartum and menopause guidance is educational. There is no obstetric clearance workflow, pelvic-floor assessment, postpartum return-to-impact test, osteoporosis risk assessment, REDs/Triad clinical screening or treatment module.
7. Before production release, run the new Alembic migration on a database backup, verify the new catalog seed in staging, complete API/mobile regression tests, and conduct a human review by qualified strength-and-conditioning and women's-health professionals.
