# Forecasting guide

## In this guide

- [Choose a mode](#choose-the-right-contract).
- [Check a question before saving](#before-saving).
- [Choose an Adaptive Deadline](#choose-an-adaptive-deadline).
- [Record a One-Shot judgment](#one-shot-forecasting-rules).
- [Interpret scores and calibration](user-guide.md#learn-from-the-results).

Reckonsolve is for calibrated observational judgment. Choose a question with real uncertainty and a clear observation or source for checking the answer.

## Choose the right contract

| Situation | Mode |
| --- | --- |
| The outcome will become fixed and knowable later; you may update beliefs along the way. | Adaptive |
| The answer already exists, but you have not looked; you settle one final guess before checking. | One-Shot |
| Your choices could materially steer the result. | Check whether a fixed intervention policy would make the question admissible. |

## Before saving

Check these questions before committing the forecast.

- Am I mainly observing the outcome, or could my later choices materially steer it?
- Is there a clear target, source, and measurement convention for checking the answer?
- If I can influence it, have I set a clear policy that covers my choices?
- For Adaptive, does the Deadline cover a meaningful forecasting window?

A policy-conditioned question can be admissible when its intervention policy is objective, realistic, and covers the ways you could materially affect the outcome. For Adaptive, write the policy in Resolution Criteria before committing. A material breach makes the prediction Invalid. Real-world welfare takes precedence over preserving a score. See [admissible questions and intervention policies](../product-spec.md#352-admissible-questions-and-intervention-policies) for the full product rules.

Descriptions are optional. It is good practice to choose the source or measurement convention before looking and record it in Background for a One-Shot or Resolution Criteria for Adaptive.

## Choose an Adaptive Deadline

The Forecast Deadline is permanent. Save any revision or Review strictly before it. Expected Resolution is a separate planning date you can edit. Choose the horizon first, then use a shortcut if it fits. See [how to set the Deadline](user-guide.md#adaptive-choose-a-forecast-deadline).

Choose the window before learning the answer. Think about how long a forecast will remain
useful if the outcome stays uncertain. A likely answer date, a distant safety buffer, or
a preferred score can pull your choice away from that window. Adaptive scoring uses the
earlier of the Deadline and the time the outcome became fixed and knowable under your criteria.

## One-Shot forecasting rules

Use this section for a final guess made before checking an answer that already exists. Apply the [same checks before saving](#before-saving) and preserve the guess you actually made. Adaptive Deadline, revision, and trajectory rules do not apply to One-Shot. The [product specification](../product-spec.md#36-one-shot-prediction-contract) governs the implemented contract.

### What belongs in One-Shot

Use One-Shot when an answer already exists, you do not know it yet, and you can
ordinarily check it soon after writing your final forecast. The forecast can be one Yes
probability or five Numeric quantiles. You may think, estimate, and change draft numbers
before deciding on the final set. Only that final set is the forecast you record. The
important order is **final forecast first, check the answer second**.

For example, stand near a tree, write down your final q05/q25/q50/q75/q95 height
estimates, then measure it. A Binary version could ask whether that same tree exceeds a
stated height. You may enter your note and the measured answer into Reckonsolve later.
Your later app entry is an honest transcription, not a claim that Reckonsolve witnessed
the earlier decision. If Reckonsolve is available before you check, you may save the
forecast first and enter the answer afterward.

One-Shot is not a shortcut for a question whose answer does not exist yet and may evolve
while you learn more. Use the ordinary Adaptive mode for that kind of ongoing
uncertainty. If you can steer the result, check whether a realistic policy can
hold your influence fixed. A short wait does not turn a goal into an observation.

### Define the answer before looking

Consider which tree, person, object, record, or result you mean and how you will check
it. For a measured quantity, consider the unit, measurement method, endpoints, and
rounding that could change the answer. For Yes/No, make the threshold and source clear.
Choose the source and measurement convention before looking. Use optional **Background** to record them when ambiguity matters, and **Rationale** to record the clues, assumptions, or comparisons that led to your forecast.

The height of a tree can exist before you forecast it. For One-Shot, the reveal is when
you check the previously unknown answer by your chosen method. If a pending exercise turns out to be unresolvable as defined, mark it **Invalid** and start a new question with a clear convention.

### Record times without false precision

Reckonsolve always records when you entered a One-Shot forecast or answer into the app.
You may also report when you finished the forecast in your phone note and when you
checked the answer. These are useful for memory, but One-Shot Brier and WIS do not use
elapsed time. Approximate times, two events noted within the same minute, or missing
times do not prevent a score. Do not invent precise seconds for an event you recorded
only approximately. An optional note can say when you started thinking; earlier drafts
do not have to be transcribed.

The app cannot verify an external note or prove whether you had seen the answer. Enter a
One-Shot only when you are satisfied that your final values preceded your check. This is
a personal learning record, so the useful safeguard is honest labeling and preserving
what was entered and corrected, not an evidence upload or a long attestation form.

### Read scores and correct copying mistakes

One Binary probability receives one ordinary Brier score after its Yes/No answer is
entered. One Numeric distribution receives one five-quantile WIS after its actual value
is entered. No Forecast Deadline, revision trajectory, or update score is implied.
Individual scores appear after Save; the creation screen does not show a live score
while you copy values beside an already-known answer.

If you copied a probability, quantile, measured answer, or reported time incorrectly,
use [**More → Correct Transcription**](user-guide.md#correct-a-mistake). Use it to match
what you wrote or observed. Reckonsolve scores the corrected facts and retains the
original entry and every correction. Optional reasoning, Journal notes, and a later
Postmortem can explain what you learned.

Open **Performance** and look for **One-Shot Binary** and **One-Shot Numeric**.
Binary shows mean Brier and probability calibration. Numeric shows percentile
and interval calibration. Each answered Prediction counts once using its current
corrected facts. **Answer Pending** and **Invalid** records do not count.
Reported times do not change eligibility or weight. Adaptive and One-Shot
results stay separate, and raw Numeric WIS is never averaged across questions.

A single result does not prove calibration, and choosing which phone-note
exercises to enter can bias a collection. Record misses as well as hits if you want the
summary to teach you something. See the [analytics section of the user guide](user-guide.md#11-one-shot-analytics)
for examples, filters, uncertainty, and whole-number ties.

### Keep a recoverable copy

Use a [verified SQLite backup](user-guide.md#back-up-and-export) to recover One-Shot forecasts, checked answers, and correction history with the rest of your journal. For analysis, the CSV bundle includes separate original and effective records, reported and app-recorded times, and transcription snapshots.

