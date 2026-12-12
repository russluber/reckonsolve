# User guide

Reckonsolve v0.9.0 provides the Journal-centered desktop: Journal, New Prediction, Prediction Detail, comprehensive Performance and Settings with reviewed journal relocation. The [release record](../archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) identifies technical checks, final integrated visual approval and source publication. An installed snapshot retains its earlier interface until deliberately replaced; use the controlled update procedure below when adopting newer source.

Returning from a Prediction refreshes Journal membership and keeps the prior browsing vicinity. Keyboard focus returns to a current Question nearby, or search if no result remains. A newer action you take while results load keeps focus.

Journal, New Prediction, Prediction Detail, Performance and Settings keep a centered working area when the
window is wide. Journal and Detail share a reading width; Performance has a slightly
wider area for paired sections and charts. Journal keeps questions, forecasts and
controls together. Each fits smaller windows, and Reckonsolve remembers your chosen window
size and maximized state.

New Prediction keeps its familiar, narrower form centered inside that same working
surface in both Adaptive and One-Shot modes. Longer forms and expanded optional
sections retain ordinary scrolling.

Settings pairs preferences and journal location with the administration tools in a
compact two-column layout. Its ordinary options fit together without scrolling.
Long result messages, paths or enlarged text can still expand safely when needed.

A subtle square-edged outline contains the working surface. In wider windows, a slightly deeper
background separates the side margins from the centered content in both themes.

Scrollbars show a thin thumb at rest, expanding on hover, keyboard focus or dragging
inside the same wider grab area. Content stays in place. Dragging, clicking the track,
the mouse wheel and ordinary keyboard scrolling remain available.

Detail uses flat reading sections. Thin lines separate Timeline entries, with the
event name and recorded date/time together. Narrow panes wrap these headings while
keeping the full text and historical actions available.

Journal Entry headings keep Correct Entry compact beside their date/time, with the
entry text directly underneath. Numeric Journal entries omit repeated forecast
summaries; the committed header and forecast revision entries retain the full values.
Binary keeps its short Forecast at the time percentage below the entry. Stored
historical anchors and transparent correction history remain intact.

Other read-only sections also use flat edges and rules. Task forecast context is
unboxed, selectable body text; editable fields and buttons remain visually distinct.

Journal preview rows use rounded mode/status chips and quieter outlined tag chips,
matching Detail. Tags show their current names and wrap when needed.
Lifecycle labels use the same Title Case and colors on both screens. Open uses
blue, Locked and Answer Pending yellow, Resolved green and Invalid orange.
The outcome row aligns each chip with its neighboring text. Actual values have
stronger emphasis than their labels and dates; smaller type/tag chips sit below.

The toolbar is separated from the page by a thin rule. Journal's search field has
a magnifying glass, with another rule separating its controls from results. Detail
places the Question above rounded mode/status chips and quieter outlined tag chips. Its two panes share
a vertical separator that follows the current reading/writing proportions. Numeric
intervals include thin-line, thick-line and median-mark legend symbols beside text.

## In this guide

- [Install and open the app](#install-and-open-the-app).
- [Choose a mode](#choose-a-mode) and [enter a forecast](#enter-a-forecast).
- [Revisit a prediction](#revisit-a-prediction).
- [Add an answer](#add-an-answer) and [correct a mistake](#correct-a-mistake).
- [Find and organize your journal](#find-and-organize-your-journal).
- [Read scores, calibration, and worked examples](#learn-from-the-results).
- [Back up and export](#back-up-and-export).
- [Find your data](#where-data-lives).

Use the [forecasting guide](forecasting-guide.md) to check a question, choose an Adaptive Deadline, or make a One-Shot forecast.

## Install and open the app

Reckonsolve is a Windows desktop app distributed as source. Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from your checked-out repository:

```powershell
uv tool install .
uv tool update-shell
```

Reopen the terminal and run `reckonsolve`. `rsc --help` opens help for its matching CLI. After updating the checkout, `uv tool install --force .` refreshes the installed commands; installed tools do not automatically follow source edits.

For development, use `uv sync --locked`, then `uv run reckonsolve-dev` or `uv run rscd`. These use a separate development database. [Development and testing](../maintainer/development.md) also describes disposable test profiles.

### Adopt the redesigned source

An installed tool is a separate snapshot. The published redesigned source is
[v0.9.0](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0).
Identify the source checkpoint being installed and retain its dependency lock
rather than relying on the version string alone. Updating the tool is a separate
step from testing the checkout.

1. In the currently compatible app, record the active database path from Settings,
   including any previously selected location. Keep the fixed identity/bootstrap
   folder and its location metadata.
2. Use the currently compatible app's **Back Up Now** to create a verified complete
   SQLite recovery file outside generated build/test folders. Close all stable and
   development desktop windows and matching CLI commands before replacing the tool.
   Retain a compatible earlier build and the backup together. CSV is analytical.
3. From the approved clean checkout, prepare the same runtime versions used in
   verification. These commands create only the checkout environment and a dependency
   constraints file:

   ```powershell
   uv sync --locked
   uv export --locked --no-dev --no-emit-project --output-file build/adoption/runtime-constraints.txt
   ```

4. Once the update is approved, refresh the complete installed GUI/CLI tool together:

   ```powershell
   uv tool install --force --python .venv/Scripts/python.exe --constraints build/adoption/runtime-constraints.txt .
   ```

   The interpreter comes from the verified checkout environment. Keep generated
   constraints/artifacts available until the update succeeds. Do not run an older
   GUI or CLI against the upgraded active journal.
5. Open the updated desktop first. A supported older journal receives a verified
   pre-upgrade SQLite copy. If Saved Views exist, review their retirement and recovery
   location; cancellation retains the old active journal. Unsupported archives are
   refused before migration or repair. Do not combine adoption with a journal move.
6. Confirm the same active path, representative existing predictions and history,
   separate four-contract Performance results, and the matching updated CLI. Make
   another verified SQLite backup after successful adoption. Keep the pre-upgrade
   copy and earlier build until their cleanup is explicitly chosen.

For a return to the earlier build, preserve a complete current backup first, close
all matching processes and restore the **pre-upgrade** recovery copy at the same
recorded active path before opening the compatible earlier build. Reinstalling old
code does not downgrade schema 21. That older copy cannot contain later work; retain
the current backup and do not merge or rewrite its history. After any relocation,
follow [location recovery](#move-your-journal) rather than deleting bootstrap files,
old-path protection or location notices. Stop and preserve the files if authority
or compatibility is uncertain.

## Choose a mode

**Adaptive** is the default. Use it for an uncertain outcome that will become knowable later. Set a permanent Forecast Deadline, then revise your forecast as evidence changes before that deadline.

**One-Shot** is for an answer that exists but you have not checked. Estimate a tree's height before measuring it, or give a probability that it exceeds 10 metres before checking. You can write the final guess in a phone note and enter it into Reckonsolve later, together with the answer.

In **New Prediction**, the top-right **One-Shot** button opens its tailored form. **Adaptive** switches back. Switching preserves unsaved drafts.

Both modes are for uncertain, objectively resolvable observations. If your actions could steer the result, [check the question before saving](forecasting-guide.md#before-saving).

## Enter a forecast

Choose **Binary** or **Numeric**:

- **Binary:** write a Yes/No question and your probability of Yes, from 0% to 100% in whole percentages.
- **Numeric:** write a question about one quantity; choose its unit, decimal precision, and continuous-style or whole-number constraint; then enter five percentiles.

Both Adaptive and One-Shot Binary creation offer preset buttons from **10** through **90** in ten-point steps. Clicking one fills the probability input; you can adjust it before saving. Type a value, use Up/Down, or click the quiet **− / +** controls to change it one percentage point at a time.

| Value | Meaning |
| --- | --- |
| q05 | Your 5th percentile. |
| q25 | Your 25th percentile. |
| q50 | Your median, or 50th percentile. |
| q75 | Your 75th percentile. |
| q95 | Your 95th percentile. |

Values must follow `q05 <= q25 <= q50 <= q75 <= q95`; ties are allowed. The middle pair describes a 50% interval; the outside pair describes a 90% interval. For continuous-style quantities, roughly 5% of your uncertainty falls below q05 and 5% above q95. Whole-number forecasts can have genuine ties; the [analytics section of the user guide](#learn-from-the-results) explains their interpretation.

Unit, precision, and value constraint are permanent. Quantities are stored as exact decimals. Extra precision and crossed percentiles are rejected rather than silently rounded or reordered.

**Rationale** records why you believe the forecast. **Background** supplies context. Tags organize your archive. These are optional; placeholder prompts are never saved as your text.

### Adaptive: choose a Forecast Deadline

The **Deadline** label uses the blue accent. It remains required; hover for that
reminder, and choose a future date/time before saving.

Choose **End of today**, **End of tomorrow**, **7 days**, **30 days**, or **Custom…**. Shortcuts choose 11:59 PM on the corresponding local calendar date. Inspect the selected date/time before saving; shortcuts are conveniences, not recommended horizons.

The deadline must be in the future when Save commits and becomes permanent afterward. The picker uses the local time zone's rules for the selected date, asks which occurrence you mean during a repeated daylight-saving hour, and rejects nonexistent times. **Use another UTC offset** permits an explicit override.

Expand the **More Details** chevron to optionally add Resolution Criteria and Expected Resolution. Criteria describe how the answer will be established. Expected Resolution is an editable planning date that can surface **Ready to Resolve**; it never changes the deadline or score.

### One-Shot: record the final guess and answer

Enter only the final probability or five percentiles settled on before checking. Earlier private drafts do not need to be entered.

Background, Rationale, and Tags are visible in the main form. Background can describe context and how you checked the answer. Choose the source or measurement convention before looking when possible.

**Record date and time** is optional. It supplies a calendar date picker and segmented time field: type hours, Tab, minutes, Tab, then A or P. Shift+Tab moves backward; Up/Down adjusts the selected section. Dates start at today when enabled. Reported times may be approximate, missing, or equal to the same minute. They document the external record and do not affect scoring. Reckonsolve separately retains when you entered the record into the app.

Select **Include the answer now** to enter the Yes/No answer or measured value in the same form. Save records forecast and answer atomically. Scores appear only after Save. Without an answer, Detail shows **Answer Pending** and offers **Add Answer** later.

One-Shot has no Forecast Deadline, Expected Resolution, ordinary forecast updates, or Forecast Reviews. It is not a deadline bypass for ongoing future-event forecasts.

## Revisit a prediction

Open a Question from **Journal**. Detail shows the forecast, lifecycle, metadata and causal Timeline. **Back to Journal** refreshes the preserved retrieval and returns near the area you were browsing. A changed or removed result is not temporarily forced into that view.

**+ New** is available from Journal, Detail and Performance. Creation hides Performance and Settings. Back returns to its origin; entered work offers Keep editing or explicit discard across both retained modes. Ordinary Adaptive and unanswered One-Shot saves clear the creation task and return to Journal with a quiet confirmation. An answered One-Shot opens its Detail. Performance returns to its own origin even after a Settings detour.

An Open Adaptive prediction offers:

- **Revise:** append a changed probability or complete five-quantile forecast as an immutable revision.
- **Still at … / Keep Forecast:** record a Forecast Review that retains the forecast without inventing a revision. It advances Last considered.
- **Journal:** add reasoning or evidence without changing forecast or refreshing Needs Attention.

At the Forecast Deadline, an unanswered Adaptive prediction becomes **Locked**. Revisions and Reviews stop; Journal, Resolve, and Mark Invalid remain available. A waiting One-Shot permits Journal entries and metadata work, but no revision or Review.

Adaptive Detail keeps the committed forecast above independently scrolling TIMELINE and OVERVIEW panes. Open/Locked reading gives more room to Timeline; Resolved/Invalid reading gives both panes equal width. Revise and Journal writing open on the right with more writing space. **Overview / Revision · unsaved** lets you consult saved context without losing the draft; the tab identifies Overview without a repeated heading beneath it. **Commit Revision** saves a complete changed forecast; failed saves retain entered values. **Current Revision**, beside the Timeline heading, jumps to its marked saved event. It remains reachable with the Newest first / Oldest first control while history scrolls. Expand longer Journal text and earlier body versions when needed. Long criteria have a wider read-only view.

Leaving entered Detail work offers Keep editing or explicit discard. Changing appearance retains it. Edit Details and restricted terminal actions are under **More**. One-Shot shares the two-pane style: results, inline later reflection and visible Journal Entries are on the left; context and disclosed original facts/corrections are on the right. Answer Pending leads with the saved forecast. Answered reading gives Checked Answer its own line, followed by a prominent full-width Brier or WIS scorecard. Thin rules separate Postmortem, Journal Entries and the other reading blocks; Overview starts with any saved Resolution Criteria, followed by available Background/Rationale and other context. Compact chevrons expand recorded history, times/facts and originals/corrections. Reported dates and app-recorded dates are grouped separately. Corrections show what changed first; expand Complete Recorded Snapshots for every Before/After fact. Resolved and Invalid reading uses equal-width panes. One-Shot has no Adaptive updating controls.

In One-Shot Numeric Results, **Score Breakdown** groups the contributions to WIS, median error and separate 50%/90% interval diagnostics. Weighted contributions are separate from raw interval scores; the main WIS stays above the disclosure. Existing exact values and units are retained.

While a One-Shot answer is pending, Results starts with Journal Entries. Adding
the answer makes the Checked Answer and scorecard appear above them.

Adaptive Overview also uses compact chevrons for **More Information**, **Probability History** on Invalid Binary records and **Latest Committed Distribution** on terminal Numeric records. Click or focus the control and press Space to reveal its existing content. Fresh ordinary visits use the established collapsed defaults; directly visible charts on nonterminal records stay visible.

These chart sections separate reading guidance from history/scoring context. Numeric shows the exact latest forecast and clearly warns when a different revision was used for scoring. More Information separates optional facts and prose. The framed **Numeric Scorecard** groups median accuracy and interval coverage; expand **WIS Breakdown** for the chart, initial/final comparison and exact supporting diagnostics.

The framed **Binary Scorecard** shows Initial/Final Brier and the Final Eligible Forecast. **Show Timing & Updating Details** expands the existing diagnostics inside it. Corrected Journal entries use **Show Edit History**; Adaptive terminal corrections use **Show Resolution History** and **Show Reason History**; Question/criteria changes use **Show Definition History** in either mode/type. Each underlined control reveals its records in place and changes to **Hide…**, with a count beside the history. Focus a link and press Space or Enter to activate it. Expanded text fits its content after resizing, retaining paragraph breaks and selectable originals. Earlier versions retain their original dates and exact search navigation; unscored results remain explicit.

Gold **Checked Answer** text in One-Shot Results gives the exact outcome or value. The Numeric header shows its position with a gold diamond and legend. An answer outside the interval expands the display range while the blue forecast bands stop at their saved percentiles. Transcription corrections display the effective facts, with originals available in history. Pending records show the forecast. Invalid uses the same orange status in Journal and Detail.

On Adaptive Numeric records, **Unit** and **Decimal Places** stay visible directly below Resolution Criteria in Overview or Archival Context. These fixed definition facts are selectable; they are not repeated inside More Information. That disclosure holds remaining optional context and definition history, with an explicit message when nothing additional is recorded.

## Add an answer

Adaptive **Resolve** prepares the outcome, when it became fixed and ascertainable under your criteria, and optional factual notes on the right. Expand the **Postmortem (optional)** chevron to write reflection. A separate final confirmation reviews the terminal decision. That effective time differs from when you enter the answer. Use recording time only if the answer became knowable now; otherwise enter the defensible earlier time with its correct UTC offset.

Adaptive scoring uses effective time. Forecasts at or after the scoring cutoff stay in history but do not count. An outcome already fixed at or before the first Adaptive forecast is explicitly unscored.

Resolved Adaptive Detail leads with the effective outcome or actual value and its existing Trajectory Brier or WIS. **Forecast used for scoring**, below the score and beside effective/recorded times, opens the eligible forecast context; an earlier scored forecast is distinct from the latest committed revision. An unscored result shows its explanation. Invalid Detail leads with the recorded reason and **Not scored**; **Last forecast · Not scored** occupies the same position and retains access to the saved forecast. A corrected reason keeps the original decision date and labels the later correction separately.

Overview holds factual Resolution notes, saved Postmortem and supporting score details. **Write/Edit Postmortem** and eligible **Skip** sit beside **More**; **Correct Resolution** and **Correct Reason** are inside More. Terminal Timeline events use their actual recording times, with complete before/after versions in history. Numeric **Latest committed distribution** starts collapsed on terminal records; it depicts the latest saved forecast, which can differ from the forecast used for scoring.

One-Shot **Add Answer** records the checked answer and optionally when you checked it. The answer can predate the guess physically; you must have guessed before looking. Documentary times do not create an Adaptive scoring window.

Resolution is a one-way terminal decision. **Write Postmortem** adds reflection later: on the right for Adaptive, inline below One-Shot results. A nonblank reflection-only addition/edit saves directly. Clearing it, **Skip**, and mixed factual corrections retain confirmation. **Needs Postmortem** surfaces resolved entries without reflection; Skip dismisses the queue item while permitting reflection later.

On One-Shot Detail, confirming Skip shows **Postmortem Skipped** with its date, without a prominent Write button. To change your mind later, choose **More → Write Postmortem**. The original Skip remains in history; later reflection appears normally with **Edit Postmortem**, and the entry stays out of Needs Postmortem.

Both modes retain the original Skip date and show **Previously Skipped** while a later Postmortem is present.

## Correct a mistake

Adaptive belief changes use **Revise** before the deadline. Saved revisions are never overwritten. Terminal corrections can repair an outcome or effective time while preserving the original; score-affecting changes require an explanation.

One-Shot **More → Correct Transcription** repairs a copied probability, percentile, answer, or reported time. Edit and review the complete proposed facts inside one dialog before confirming. The original and each correction remain inspectable. Scoring uses the latest effective facts once. This repairs the record of your earlier guess; it does not add a new guess after seeing the answer.

Journal corrections show the latest body at the original Timeline position. Open **Edit history** for earlier versions. Question and Resolution Criteria clarifications retain Definition history; Background and tags are ordinary editable metadata. A material change to the target, source, threshold, or measurement convention requires preserving the original as Invalid and creating a new prediction.

**Mark Invalid** preserves a question that cannot fairly be resolved and excludes it from scoring. **Delete** is limited to untouched Open creation mistakes; meaningful or terminal history cannot be deleted through the normal interface.

## Find and organize your journal

Journal is home. **All**, **Unresolved** and **Needs Postmortem** are quiet views without counters. Unresolved includes Open/Locked Adaptive and One-Shot Answer Pending. Needs Postmortem includes Resolved records with blank effective reflection and no explicit Skip.

Read each Journal row from the question to the forecast values. A scoring or
correction label appears beside the values when it affects their interpretation.
The outcome, lifecycle and dates are grouped together, with mode, type and tags
below. **Unscored · No eligible forecast** identifies a resolved Adaptive outcome
with no forecast before the cutoff. **Last forecast · Not scored** identifies the
historical forecast on an Invalid row.

In Performance and Settings, the notebook icon in the right-hand toolbar has the tooltip **Journal**. It opens your current Journal view directly, retaining its search and filters. **Back to …** separately returns to the recorded source page, even when that destination is also Journal.

Settings also offers the **Performance** chart icon. It opens the report with its current session filters, expanded detail and useful reading position. Back from Performance continues to the underlying Journal or Prediction; a Settings detour preserves that original return destination.

Enter ordinary words in **Search predictions**, then press **Enter** or **Search**. Editing text removes the prior listing/count until you submit, so old rows cannot be mistaken for the new query. Clearing text retrieves the blank-search view. All words is the default; quoted phrases match within one source. Search narrows the selected view and filters. Results explain non-Question matches; extra passages are behind a disclosure. **Include superseded history** permits clearly labeled earlier versions and opens their exact source in Detail. A formerly current Journal passage that changes is opened at its original entry with current text and a changed-text explanation, without false match emphasis.

**Filters** edits one draft: mode/type, searchable existing tags with All/Any matching, optional inclusive From/Through dates, word matching and history inclusion. Each date boundary has its own checkbox. Unchecked boundaries are ignored; incomplete or reversed enabled dates apply nothing. Apply commits the complete draft; Cancel changes nothing. Clear filters clears only that draft. Applied constraints appear as removable chips. **Reset View** restores the complete Journal default, including text, view, constraints and sort.

Automatic sort is **Recently active** for blank text and **Relevance** for search. An applicable manual sort persists until changed/reset; clearing text discards manual Relevance. Last active reflects substantive committed work, not reading, automatic locking, ordinary repairs or Skip. Numeric rows keep five exact percentile/value groups close together with consistent gaps and the unit once; the headings are 5th, 25th, 50th, 75th and 95th. Unusually long values reflow in order with their labels. Binary percentages and Numeric values use the same forecast text size, below the Question's emphasis. Resolved Adaptive rows identify the scoring-eligible forecast and excluded later revisions; Invalid and unscored cases remain explicit. Load more continues the same retrieval.

The full matching-Prediction count accompanies text/advanced results; ordinary browsing, a quick view alone or a manual sort alone has no count. A return or background check of the same retrieval keeps readable rows while checking current data, retaining unchanged rows and focus. A new retrieval still hides the previous listing until its own results arrive. Failure clears retained results and has a different message from successful zero results. Try again is offered for an identified temporary read failure; Repair search opens Settings only for an identified rebuildable projection problem.

**Manage Tags** is in Settings and confirms rename, merge and removal. Saved Views are retired. Upgrading an older supported journal preserves a verified complete recovery copy and requires confirmation where configurations exist; forecasting history remains intact. CLI opening directs review-dependent upgrades to the desktop.

Use the quiet sun/moon control to select the opposite appearance without leaving the page or clearing work. Settings offers **Follow Windows / Light / Dark** for the same remembered preference. Only Ctrl+N, Journal-only Ctrl+F and eligible Ctrl+, remain as app navigation shortcuts; native modal dialogs keep control of their own keys.

While typing in a Prediction form, press **Ctrl+Enter** to activate its current
primary button, such as **Save Journal Entry**, **Commit Revision** or **Create Prediction**.
This also works with keypad Enter, single-line fields and date/numeric text input.
Required checks, review and confirmation steps still apply. Ordinary Enter starts
a new line in multiline text; Escape keeps its existing cancellation behavior.
The shortcut is listed in Settings and in the primary button's help.

**Settings → Dates and Time** selects **DD-MM-YYYY**, **MM-DD-YYYY** or **YYYY-MM-DD** (initially YYYY-MM-DD) for desktop date readouts and pickers. This preference survives restart and moving the journal. Reckonsolve follows Windows’ time zone; Settings shows its name and current offset. Ordinary timestamps omit the repeated offset, while exact time entry and consequential confirmations retain offset/daylight-saving cues. Documentary One-Shot times retain any supplied offset. The setting changes presentation only: saved instants, date-only facts, typed prose, filenames, CLI output and CSV formats stay as recorded.

## Learn from the results

This section explains Adaptive and One-Shot Performance in plain language. Its numbered subsections below refer to this analytics chapter. You do not need
to memorize formulas. Start with the routine below; use the later sections when
a particular label or chart is confusing.

**New to Numeric forecasts?** Read Sections 6 → 7 → 8 in order. They build from
entering your five numbers, through interpreting outcomes, to judging revisions.
For Binary basics, start with Section 4. For One-Shot exercises, start with Section 11;
timing and updating guidance elsewhere applies to Adaptive predictions.

Performance always shows all four sections: Adaptive Binary/Numeric, then One-Shot Binary/Numeric. Pairs stack when space is limited. It is the same report from Journal or Detail and does not inherit their filters. Binary sections lead with score and calibration; Numeric sections lead with 90% interval, Median and 50% interval balances, separately for continuous-style and whole-number quantities. Expand calibration tables, percentile detail or updating diagnostics when needed.

The compact **Tag / Reset View** strip stays visible while you scroll. Tag applies to every section and lists the current shared tag library, including tags with no eligible results. Each Numeric section has its own exact **Unit** selector. These controls change scope, not forecasting history or score rules.

During this app session, Performance retains tag, both units, expanded detail and reading position across visits while refreshing committed results. A fresh app session starts with All tags, All units, collapsed details and the top of the report. **Reset View** restores those same defaults without deleting results or changing history.

An existing tag with zero eligible observations remains selected. A verified deleted tag returns to All tags with an explanation; a confirmed merge follows its known target, including that target's earlier members once each. A failed read proves neither deletion nor unit disappearance. An unavailable selected unit stays selected with a section error until you explicitly change it. Empty results, an unavailable section with Try again, and a whole-report load failure have distinct messages; failures do not show old values as current results.

Quick navigation: [Binary calibration](#4-binary-calibration-read-the-table-first),
[Trajectory Binary numbers](#5-trajectory-binary-what-the-compact-summary-means),
[Numeric calibration and ties](#6-five-quantile-numeric-calibration),
[uncertainty bars](#7-what-95-wilson-means),
[WIS and updates](#8-numeric-scores-and-updating-what-you-can-compare),
[older databases](#9-older-databases-and-retired-models),
[individual scorecards](#what-can-i-see-for-one-prediction),
[One-Shot Performance](#11-one-shot-analytics).

**The purpose is to improve your next forecast, not to make every chart look perfect.**
One surprising outcome is not evidence that your method is broken. Look for
repeated patterns, inspect the underlying questions, and change one habit at a time.

### Start here: Which numbers can change what I do?

**You do not need to use every number on this page.** Start with calibration and
the Numeric outcome-balance tables. Use scores afterward to inspect particular
forecasts and revisions. Timing weights explain a score; they are not improvement
targets.

| What you want to know | Look here first | A concrete next step if the pattern persists |
|---|---|---|
| Am I assigning Yes too much probability? | Binary Mean Forecast versus Observed Yes, with the bin's Count | If a comparable group averages 64% but only 45% resolve Yes, review whether you ignored the base rate or double-counted evidence. Before a similar new forecast, write down the base rate before adjusting for the case. |
| Am I underestimating how large a quantity can be? | Numeric 90% Interval: Above; q95 calibration | Repeated upper-tail misses suggest checking omitted delay/cost/growth scenarios. List plausible high outcomes before choosing your next q95. Do not move every percentile upward automatically. |
| Is my central estimate too high or low? | Numeric Median Balance | With few ties, persistently more outcomes above the median suggests estimates that are too low; the reverse suggests too high. Compare your next median with similar past cases. |
| Are my ranges too narrow? | Numeric 50%/90% Interval: Below, Inside, Above | If both tails miss too often, list sources of variation you omitted and consider broader intervals where that evidence warrants it. If misses are on only one side, investigate location or that tail first. |
| Are revisions helping in hindsight? | Binary Mean Updating Gain and helped/tied/hurt counts; Numeric better/equal/worse pairs | Read a few helpful and harmful revisions. Keep an evidence-gathering habit that explains the helpful cases; test whether the harmful cases reflect overreaction. More updates is not itself the goal. |
| Why does a Binary score stay near 0.25? | Average Forecast Weight and Average Neutral Weight | Check whether much of the planned period received neutral scoring after early resolution. This explains the score; it does **not** tell you to change probabilities or move the recorded outcome time. |

For whole-number Numeric forecasts, read the tie bands before diagnosing bias.
For any group, a tiny sample can look extreme just by chance. The point is to
choose an investigation, not to obey an automatic correction formula.

#### What a score cannot prescribe

There is no honest rule like “Brier is 0.18, so subtract 10 percentage points next
time” or “WIS is 3, so double every interval.” Those scores summarize losses;
different mistakes can produce the same score. A good forecast can have an unlucky
outcome. Calibration patterns plus the original reasoning help distinguish
possible causes.

Use this loop: **notice a repeated pattern → inspect its predictions → choose one
prospective habit → gather more outcomes → reassess**. For example, if deadlines
repeatedly miss on the late side and the notes omit handoff delays, your next
experiment is to account for handoffs—not to add an arbitrary amount to every
forecast. If the archive is still mostly test data, none of its patterns diagnose
your real forecasting habits.

That is the purpose of Performance: finding questions worth investigating and
tracking the consequences of your forecasts. It is not an automatic coach. For a
small personal archive, the individual scorecards and Postmortems can be more
useful than the headline averages. More summary metrics would not, by themselves,
solve that problem.

### 1. A useful five-minute review

1. **Choose the forecasts you mean to study.** Read the relevant Adaptive or
   One-Shot section. Use a
   meaningful tag if you want to study one subject. Avoid choosing a subset only
   because it makes your results look good.
2. **Check the sample size.** Only eligible resolved predictions count. A graph
   based on a few outcomes is a description of those outcomes, not a reliable
   diagnosis of your forecasting ability. Filtering makes samples smaller.
3. **Read calibration before chasing a score.** For Binary, compare Mean Forecast
   with Observed Yes. For Numeric, inspect the five percentiles and whether
   outcomes fall below, inside, or above your intervals.
4. **Pick one persistent pattern to investigate.** For example: “My high-probability
   Yes forecasts happen less often than I say,” or “Actual quantities keep landing
   above my upper bound.” Open some of those predictions from Journal and
   read their reasoning, revisions, and outcome evidence.
5. **Write one concrete experiment in your journal or Postmortem.** For example:
   “Before my next delivery-time forecast, check similar past deliveries and list
   one reason this delivery could be unusually late.” Gather more outcomes before
   judging whether that habit helps.

It is also a valid conclusion to write: **“Not enough evidence to change anything.”**
The app does not automatically recommend or modify probabilities or percentiles.

### 2. Know which forecasts you are looking at

The Adaptive pair covers future-event forecasts with a fixed Deadline. The One-Shot pair covers exercises where you settled a forecast before checking an existing answer. All four sections remain present; there is no mode/type view selector, universal score or combined-mode denominator.

| Section | Which predictions? | Main feedback |
|---|---|---|
| Trajectory Binary forecasts | Adaptive Yes/No predictions | Time-weighted Brier, plus separate final-probability calibration |
| Five-quantile Numeric | Adaptive quantity predictions | Five-percentile calibration, interval outcomes, and update direction |
| Binary One-Shot | Answered One-Shot Yes/No exercises | Ordinary mean Brier and probability calibration |
| Numeric One-Shot | Answered One-Shot quantity exercises | Five-percentile calibration and interval outcomes, with separate continuous/whole-number groups |

These four contracts cover Binary and Numeric in Adaptive and One-Shot modes. An archive containing older models is refused as a whole, never converted or partly displayed (Section 9). Continuous-style and whole-number Numeric predictions have separate calibration displays.

**Filters:** Tag scopes the whole report; each Numeric Unit selector affects only its own section. Unit matches the exact saved label, without conversion: `days` and `hours` remain different. Each section uses its own eligible model and measurement group, so counts need not match. Performance has no date-range control; Journal dates filter browsing separately.

**What does not count:** Open, Locked, and Invalid predictions do not score.
For Adaptive, an outcome already fixed at or before the initial forecast is
explicitly unscored. One-Shot instead records a guess made before checking an existing answer; reported times do not select its observations. An empty section or “Not available” is not a score of zero.
One prediction contributes once, not once per revision, Review, or Journal entry.

#### What is averaged, and over what?

**Mean means average.** Unless a label identifies a bin or revised pair, a
Trajectory Binary average gives each eligible resolved prediction one equal vote.
It is not weighted by the number of revisions or by how long the prediction ran.

| Display | What goes into it? |
|---|---|
| Mean Trajectory Brier; Mean initial/final Brier; Mean hold-initial trajectory; Mean Updating Gain | One corresponding value per eligible resolved Trajectory Binary prediction |
| Average Forecast Weight; Average Neutral Weight | One weight per eligible resolved Trajectory Binary prediction |
| Binary Mean Forecast in a bin | One final eligible probability per prediction in that bin |
| Observed Yes | Yes outcomes divided by resolved predictions in that bin |
| Numeric percentile frequencies and outcome balances | One scored forecast/outcome per eligible prediction in that measurement group and current filters |
| Numeric better/equal/worse percentages | Eligible revised pairs only; unrevised forecasts are listed separately |

For example, one Binary prediction has Forecast Weight 20% and another has 100%.
**Average Forecast Weight is 60%**, even if one lasted an hour and the other a
month. Average Neutral Weight is 40%. These labels describe average calculation
weights across predictions, not your accuracy, activity level, or the fraction
of the total score earned by each component.

### 3. Two different questions: calibration and score

**Calibration:** “Do my stated chances match how often things happen?”
If many comparable 70% Yes forecasts come true about 70% of the time, that is
consistent with calibration at that probability.

**Score:** “How well did the forecast perform against the actual outcome?”
A score can reward useful precision and penalize confident mistakes. Lower Brier
and lower WIS are better under their respective rules.

These are not interchangeable. Always forecasting 50% in a roughly half-Yes
collection might be calibrated but not very informative. A single correct 99%
forecast receives a good score, but does not establish calibration.

Do not treat Brier as an accuracy percentage: **0.16 does not mean 84% accurate.**

### 4. Binary calibration: read the table first

#### First: what is a Binary forecast?

A **Binary forecast** assigns a probability to a question with two outcomes:
Yes or No. For “Will the repair finish by Friday?”, **70% means a 70% chance of
Yes and a 30% chance of No**. It does not mean “I am 70% certain my forecast is
correct,” and it is not a prediction that 70% of this one repair will be done.

The repair eventually produces one outcome, not a percentage. A No outcome was
possible under your 70% forecast; one No does not prove the probability was bad.
Across many comparable 70% forecasts, you would expect roughly seven Yes outcomes
per ten—not exactly seven in every group of ten.

**Worked example:** You make ten 70% forecasts. Seven resolve Yes and three No.
The observed Yes rate is `7 / 10 = 70%`, matching the stated probabilities in this
small sample. If only four resolve Yes, the observed rate is 40%. Investigate
whether the probabilities were too high, but do not diagnose a permanent bias
from ten outcomes alone. Brier scores evaluate the individual forecasts;
calibration evaluates patterns across forecasts.

#### Now read the calibration table

The trajectory section calls this **final-probability calibration**, not trajectory
calibration. It uses one last standing probability strictly before the earlier of
the effective resolution time and Deadline. It does not plot every revision.

| Column | Meaning |
|---|---|
| Probability bin | Which probabilities were grouped together: 20–29%, for example. The last bin includes 100%. |
| Count | Number of predictions in that bin, not number of revisions. |
| Mean Forecast | Average stated probability in that bin. |
| Observed Yes | Percentage of those predictions that actually resolved Yes. |

Example: 20 predictions in the 60–69% bin have Mean Forecast **64%** and Observed
Yes **45%**. Your probabilities suggested roughly 13 Yes outcomes; there were 9.
For this group, your Yes probabilities were higher than the observed frequency.
That is a reason to inspect the questions, not to mechanically change every future
64% forecast to 45%.

Mean Forecast belongs inside its bin by construction. It is not a separate test
of calibration. If it genuinely falls outside, report a bug; do not interpret it
as feedback about your skill. Empty bins have no meaningful mean or observed rate.

#### The plot is the same comparison

- **Horizontal axis:** Mean Forecast, not the midpoint of the bin.
- **Vertical axis:** Observed Yes.
- **Diagonal:** Forecast and observed frequency agree.
- **Point above the diagonal:** Yes happened more often than you predicted.
- **Point below the diagonal:** Yes happened less often than you predicted.

The Trajectory Binary plot uses separate diamonds, with **no line between bins**.
Empty bins stay empty: the app has no observation to draw there. The diagonal is
only a reference, not an interpolated forecast. A bin with one prediction necessarily observes either 0% or 100%; that does not
prove catastrophic miscalibration. The Binary table's counts matter enormously;
this chart does not provide the Numeric chart's Wilson uncertainty bars.

The unconnected-marker presentation takes inspiration from
[Metaculus's calibration chart](https://github.com/Metaculus/metaculus/blob/main/front_end/src/app/%28main%29/questions/track-record/components/charts/calibration_chart.tsx).
It is not a statistical clone: Reckonsolve retains actual bin means on the
horizontal axis, its fixed bin definitions, and one final observation per
prediction. Metaculus's additional uncertainty bands are not implemented here.

**What to try if a pattern persists:** Examine your base rates and evidence.
If high Yes probabilities repeatedly overshoot and low Yes probabilities undershoot,
your forecasts may be too extreme. If most occupied bins are below the diagonal,
investigate a general tendency to predict Yes too readily. These are different
patterns; “move everything toward 50%” is not a universal solution.

### 5. Trajectory Binary: what the compact summary means

Brier for one probability is the squared distance from the outcome. A 60% forecast
gets `(0.60 - 1)^2 = 0.16` for Yes, or `(0.60 - 0)^2 = 0.36` for No. A 50% forecast
gets 0.25 either way. Zero is best; one is the worst possible single Brier.

Trajectory Brier asks how those probabilities performed **for the time they stood**
between the initial forecast and its permanent Deadline. A late accurate revision
does not erase earlier inaccurate hours.

#### Score

- **Mean Trajectory Brier:** Average of the eligible predictions' trajectory scores.
  Each prediction has one equal vote; a month-long prediction does not outweigh a
  day-long prediction. Time weighting happens *inside* each prediction.
- **Eligible resolved Predictions:** How many predictions entered that average.

There is no universal “good” score for unrelated question sets. Difficulty and
question selection matter. A score below 0.25 beats holding 50% under the same
contract, but does not by itself prove expertise.

#### Timing

Expand **Timing and updating diagnostics** in Adaptive Binary for these supporting facts. They explain the score rather than prescribe forecasting behavior.

- **Resolved before deadline:** Effective outcome time was earlier than Deadline.
- **Reached deadline:** Effective outcome time was at or after Deadline.
- **Average Forecast Weight:** Across eligible resolved predictions, the average
  weight assigned to actual forecasts when calculating Trajectory Brier.
- **Average Neutral Weight:** Across those same predictions, the average weight
  assigned to the fixed neutral loss of 0.25 after an early outcome. The two
  averages add to 100%.

For example, if the outcome becomes known four hours into a ten-hour planned window,
the split is **40% Forecast Weight / 60% Neutral Weight**. If the outcome is not known until
the Deadline or later, it is **100% Forecast Weight / 0% Neutral Weight**. The card averages
these weights across eligible predictions, giving each prediction equal weight;
it does not add up their hours. This is not time spent using the app or reviewing
predictions. The forecast share is the same statistic previously called *Mean
active forecasting*, now shown alongside its neutral remainder. These are
calculation weights, **not percentages of the resulting score** and not a measure
of accuracy. A higher Forecast Weight is not inherently better.

After early resolution, the remaining planned time receives **neutral loss 0.25**.
This is a scoring convention, not a forecast revision or an invented 50% calibration
observation. Consequently, even an excellent short active forecast can have a
trajectory score near 0.25 when most of its planned window is neutral time.
Never move effective time or choose deadlines to flatter the score: record when
the outcome genuinely became fixed and ascertainable, and choose deadlines prospectively.

#### Updating

- **Mean initial Brier:** How the first probability scored against the outcome,
  ignoring how long it stood.
- **Mean final Brier:** How the last eligible probability scored, also ignoring duration.
- **Mean hold-initial trajectory:** The trajectory score you would have received
  by retaining the first probability for the whole active period, with the same
  neutral remainder after early resolution.
- **Mean Updating Gain:** Hold-initial trajectory minus actual trajectory.
  Positive means the recorded updates helped mechanically; negative means they
  hurt; zero means the scores tied. A tied result need not mean there were no updates.

Initial/final Brier and Trajectory Brier answer different questions. Do not expect
their averages to be equal. Updating Gain is a hindsight comparison, **not evidence
that making more revisions causes improvement**.

#### Worked example

You commit a ten-hour window. For two hours you say 20%; for the next two hours
you say 80%. The outcome becomes knowable at hour four and is Yes.

| Contribution | Calculation | Contribution to Trajectory Brier |
|---|---|---|
| First two hours | 2/10 × 0.64 | 0.128 |
| Next two hours | 2/10 × 0.04 | 0.008 |
| Remaining six hours | 6/10 × 0.25 | 0.150 |
| Total | Sum | **0.286** |

The window uses **40% your forecasts / 60% neutral score**.
Initial Brier is **0.64**; Final Brier is **0.04**.
Holding 20% would have scored `4/10 × 0.64 + 6/10 × 0.25 = 0.406`.
Updating Gain is `0.406 - 0.286 = +0.120`.

The update helped, even though the overall trajectory score is above 0.25.
**Action:** Inspect what evidence prompted useful or harmful changes. Ask whether
you could have noticed it sooner, or whether you reacted too strongly to weak
evidence. Do not add fake revisions just to look active; Reviews retain a forecast
without splitting its scored trajectory.

### 6. Five-quantile Numeric calibration

#### Step 1: Predict a quantity, not a Yes/No answer

A **Numeric forecast** describes uncertainty about a number. Compare:

- Binary: “Will this repair finish within seven days?” → a Yes probability.
- Numeric: “How many elapsed days will this repair take?” → possible durations.

In either mode, you enter **five values in the same unit**. Together they describe a
middle estimate and how far the result could plausibly fall on either side.
They are one forecast, not five separate predictions.

We will use a repair measured in days, with one decimal place and **continuous-style**
semantics: durations such as 4.2 days make sense. We first assume few outcomes
land exactly on the chosen values; Step 7 explains what changes when many do.

#### Step 2: Understand the five labels

A **quantile**, also called a **percentile**, is a cutoff in your beliefs about
the quantity. The number after `q` is a fixed probability level. **You enter the
quantity at that level**, not another probability.

Suppose you enter:

| Field | Your value | What you are saying for this continuous-style example |
|---|---|---|
| q05 | 1.0 days | Roughly 5% chance the repair takes at most 1 day; roughly 95% chance it takes longer |
| q25 | 3.0 days | Roughly 25% chance it takes at most 3 days |
| q50 | 5.0 days | The **median**: roughly half the chance lies on either side of 5 days |
| q75 | 7.0 days | Roughly 75% chance it takes at most 7 days; roughly 25% chance it takes longer |
| q95 | 9.0 days | Roughly 95% chance it takes at most 9 days; roughly 5% chance it takes longer |

Read `q95 = 9` as **“my 95th-percentile estimate is 9 days,”** not “95% chance of
exactly 9 days” or “95% confidence that I am good at forecasting.”

The probabilities are **cumulative**: the chance of at most 7 days already
includes the chance of at most 3 days. Do not add 5%, 25%, 50%, 75%, and 95%.
The median is not necessarily the arithmetic average or the most likely exact
value. q05 and q95 are not an absolute minimum and maximum.

Reckonsolve requires `q05 ≤ q25 ≤ q50 ≤ q75 ≤ q95`. Equal values are allowed;
crossed values are rejected. These five cutoffs do not specify every possible
outcome or a complete distribution beyond the outer values.

#### Step 3: See the two intervals hidden in those five numbers

An **interval** is a range with a lower and upper endpoint. Reckonsolve derives
two **central prediction intervals**, with equal probability allocated to the
two tails in the continuous, negligible-tie interpretation. The **tails** are
the unusually low and unusually high possibilities outside the interval:

| Derived interval | Endpoints | Repair example | Intended probability split |
|---|---|---|---|
| Central 50% | q25 to q75 | 3.0–7.0 days | 25% below, 50% inside, 25% above |
| Central 90% | q05 to q95 | 1.0–9.0 days | 5% below, 90% inside, 5% above |

The middle interval covers `75% − 25% = 50%` of probability; the outer covers
`95% − 5% = 90%`. **q95 is one cutoff; it does not create a 95% central interval.**
The 50% interval sits inside the 90% interval. They can have unequal distances
on either side of the median; “central” means balanced tail probabilities, not
geometric symmetry. All these intervals count their endpoints as inside.

You enter the five values; you do not choose a separate confidence percentage in
this model. The older interval-v1 model works differently (Section 9).

#### Step 4: Resolve one prediction

The repair actually takes **6.0 days**. Compare that one result with the forecast:

- Median miss: `6 − 5 = +1 day`. The actual was one day **above** your median.
- 50% interval: 6 is inside 3–7.
- 90% interval: 6 is inside 1–9.
- At or below each cutoff? q05: No; q25: No; q50: No; q75: Yes; q95: Yes.

Those are observations, not five independent outcomes. One repair contributes
once to each relevant check, always using its one final eligible forecast.

If the actual were **8.0 days**, it would be above the 50% interval but inside the
90% interval. That is an outcome your forecast allowed. If it were **12.0 days**,
it would be above both. An occasional outer miss is also allowed by a 90%
forecast. **“Inside” does not prove a good forecast, and “outside” does not prove
a bad one.** Section 8 explains how a score evaluates this individual result.

#### Step 5: Use many outcomes to check calibration

**Calibration** asks whether your probability claims match observed frequencies
over repeated forecasts. The app compares each actual with **that prediction's
own cutoffs**—not every repair against the same 7-day threshold.

**Worked q75 example:** Across 20 eligible resolved forecasts, 15 actuals are at
or below their own q75 and 5 are above. The observed frequency is
`15 / 20 = 75%`. That agrees with the q75 claim in this sample. Different
predictions may have very different q75 values.

If only 10 of 20 were at or below q75, the frequency would be 50%, not 75%.
Your upper-middle estimates may be too low: more actuals exceeded them than
you intended. Investigate the missed cases, then consider uncertainty before
changing your method. Twenty outcomes do not establish a precise long-run rate.

The **Continuous-Style Calibration** table repeats this check at all five levels:

- **Nominal:** the stated probability level: 5%, 25%, 50%, 75%, or 95%.
- **Actual ≤ q:** count and percentage of outcomes at or below their own cutoff.
  `≤` means “less than or equal to.”
- **95% Wilson:** uncertainty around that observed percentage; see Section 7.

On the plot, the horizontal position is the nominal level and the vertical
position is the observed percentage. The diagonal is agreement. A point above
it means actuals fell below that cutoff more often than intended: the cutoff
may be **too high**. A point below suggests it may be **too low**. This direction
differs from Binary calibration, where the horizontal axis is a Yes probability.

The CDF preview in Prediction Detail instead plots your quantity values against
the five probability levels. It describes one forecast before resolution; it
does not measure calibration. Its interpolation adds no calibration observations.

#### Step 6: Judge the ranges using Below / Inside / Above

**Coverage** is simply the fraction of actuals inside an interval. In Performance,
the 50% Interval and 90% Interval tables show coverage alongside the two kinds
of miss. Median Balance shows Below / Equal / Above the median.

**Worked example, 20 continuous-style forecasts with negligible ties:**

| 90% intervals | Below | Inside | Above | Interpretation |
|---|---|---|---|---|
| A | 1 (5%) | 18 (90%) | 1 (5%) | Matches the intended split in this sample |
| B | 0 (0%) | 14 (70%) | 6 (30%) | Misses concentrate above: investigate underestimating the quantity or upper tail |
| C | 3 (15%) | 14 (70%) | 3 (15%) | Same coverage as B, but both tails miss: investigate ranges that are too narrow |

This is why coverage alone is not enough. B and C both contain 70% of outcomes
but suggest different questions to investigate. The sample is illustrative,
not a threshold for declaring your forecasts calibrated or broken.

For the **50% interval**, the reference split is 25% / 50% / 25%, so misses are
expected about half the time. For **Median Balance**, the reference is roughly
half below and half above when ties are negligible. Do not aim for every outcome
to land inside every interval: a forecast that says “almost anything can happen”
is not necessarily useful. Section 8 covers the cost of unnecessarily wide ranges.

#### Step 7: Distinguish continuous-style from whole-number forecasts

Choose the type according to what the quantity **means**, not just how you want
to display it:

| Setting | Meaning | Example |
|---|---|---|
| Continuous-style | Measurements that can vary between integers | Elapsed repair time of 4.2 days; a mass of 2.35 kg |
| Whole-number | Integer-valued outcomes | Number of people who attend; number of completed tasks |

**Precision** is separate: it controls the exact decimal places stored for values.
A duration rounded to zero decimal places does not become a count. Whole-number
values must be integral even if displayed as `3.0`. The value constraint, unit,
and precision are fixed for that prediction.

Whole numbers often produce **ties**: an actual exactly equals a forecast cutoff.
Then “strictly below” and “at or below” are not interchangeable. A percentile
cutoff is allowed to have the stated probability **between** these two chances.
For instance, a valid median can have less than 50% below it and more than 50%
at or below it, because many outcomes equal it.

**Worked median example:** You forecast q50 = 3 people for ten comparable events.
Three have fewer than 3 attendees, four have exactly 3, and three have more:

- Strictly below 3: `3 / 10 = 30%`.
- At or below 3: `(3 + 4) / 10 = 70%`.
- Exactly equal: `4 / 10 = 40%`—the difference between 70% and 30%.

The nominal 50% lies between 30% and 70%. The 70% inclusive frequency is **not
by itself evidence that the medians are too high**. This pattern can be
consistent with the median claim, allowing for sampling variation.

The **Whole-Number Calibration** plot draws an open dot at 30%, a filled dot at
70%, and a band between them. **That band represents ties, not uncertainty.**
The table additionally gives a separate Wilson interval for each observed
frequency. Other percentiles use the same strict/inclusive comparison.

Inclusive whole-number intervals can cover **more** than their nominal 50% or
90% without being miscalibrated. In the extreme, if the quantity truly is certain
to be 3, all five quantiles can be 3; both intervals [3, 3] contain 100% of outcomes.
Do not widen or shift a correctly placed cutoff merely to force an exact hit rate.

Rounding or repeated quantiles can create ties in continuous-style forecasts too.
That chart still uses inclusive frequencies; when ties are substantial, exact
agreement with the nominal percentage is not a rigid target there either.

#### Step 8: Turn the evidence into one experiment

- Repeated upper misses: check omitted large-outcome scenarios before setting q95.
- Repeated lower misses: check plausible small outcomes before setting q05.
- Actuals usually above your median, with few ties: compare your next median with
  a reference set of similar cases; you may be underestimating the quantity.
- Too many misses on both sides: look for uncertainty sources you left out.

Use a recurring pattern plus reviewed examples—not one bad resolution—to choose
a change. “Include supplier delays in my next repair forecast” is an experiment.
“Add two days to every number because this chart looks bad” is not a justified rule.

### 7. What “95% Wilson” means

#### First separate three similar-looking percentages

| Term | What it describes | Example |
|---|---|---|
| q95 | One cutoff in your forecast for a quantity | Your 95th-percentile repair time is 9 days |
| 90% prediction interval | A range of possible values for one future outcome | You put the middle 90% between 1 and 9 days |
| 95% Wilson interval | Uncertainty about a frequency estimated from resolved outcomes | Five of ten actuals were at or below their medians; the observed rate is 50%, with an uncertainty interval of 23.7%–76.3% |

The prediction interval contains quantities such as **days**. The Wilson interval
contains **percentages describing a rate**, not days. One concerns where a quantity
may land; the other concerns how precisely your track record estimates a rate.

#### Why not just report the observed rate?

Suppose five of ten actuals are at or below their predicted medians. The observed
rate is exactly 50%. But another batch of ten could easily give a different rate.
You have only ten observations; you do not know the long-run rate exactly.

**Wilson** is the name of the calculation Reckonsolve uses to put an uncertainty
interval around a count divided by a total. It uses those two numbers—not the
quality of your reasoning—to quantify sampling uncertainty. The calculation
follows the [Wilson method described by NIST](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

Here is the same observed rate with progressively more evidence, using the app's
calculation (endpoints rounded to one decimal place):

| Actuals at or below q50 | Observed rate | 95% Wilson interval |
|---|---|---|
| 5 of 10 | 50% | 23.7%–76.3% |
| 50 of 100 | 50% | 40.4%–59.6% |
| 500 of 1,000 | 50% | 46.9%–53.1% |

**Same dot, different precision.** Under comparable sampling conditions, more
observations make the estimated rate more precise. A wide bar says “we cannot
pin this rate down yet,” not “your prediction interval was too wide.”

#### What does the 95% promise?

Imagine an unknown, stable long-run rate and many independent batches of outcomes.
For each batch, calculate a Wilson interval. The 95% procedure is designed so that
**about 95% of those intervals contain the true rate** under the sampling model.
Wilson coverage is approximate, not exactly 95% for every rate and sample size.

It does **not** mean there is a 95% chance that:

- your next actual value is inside the displayed Wilson interval;
- the next batch's observed percentage is inside it;
- your forecasting is calibrated.

Nor does this method assign a 95% probability to the true rate lying in this
particular interval. The 95% describes the **procedure's repeated reliability**,
not a probability calculated for the unknown rate after seeing your data.

The practical reading is simpler: **these data leave this much uncertainty about
the underlying rate, assuming independent, sufficiently comparable observations.**
The interval is not a guarantee for a heterogeneous or strongly correlated archive.

#### Worked example: Inspect a q95 result

You have 20 eligible forecasts. Only 15 actuals were at or below their q95 values:

1. The intended level is **95%**.
2. The observed rate is `15 / 20 = 75%`.
3. Its Wilson interval is approximately **53.1%–88.8%**.
4. The intended 95% is above that interval. For continuous-style forecasts with
   few ties, this is a reason to investigate underestimated upper tails.

Contrast **19 of 20**: observed 95%, Wilson **76.4%–99.1%**. The observed rate
matches the target, but the interval is broad. You cannot conclude your long-run
calibration is precisely 95% from that sample.

Use these comparisons as prompts, not an automatic pass/fail test. Looking at
many percentiles or repeatedly changing filters increases the chance of finding
an apparent discrepancy. A bar containing the target does not prove calibration;
a bar missing it does not explain why the discrepancy occurred.

#### How to read the bars in Reckonsolve

- **Continuous-style plot:** the dot is the observed rate; its vertical bar is
  the Wilson interval. Read the point's count before interpreting the gap.
- **Whole-number plot:** the band between open and filled dots represents ties.
  The table—not that band—contains Wilson intervals for the strict and inclusive
  rates separately. Do not treat the nominal level as an exact target for each
  endpoint when ties are present.
- **Outcome-balance tables:** each Below, Inside, Above, or Equal percentage has
  its own Wilson interval. For example, compare a 90% interval's Inside rate
  with 90%, not with the Wilson method's 95% confidence level.

Each Wilson interval concerns **one** reported frequency. “Pointwise” means just
that; it is not a 95% guarantee for the whole chart. Ten closely related forecasts
about one event can provide less independent evidence than ten unrelated outcomes.
There is no universal minimum sample size that makes every conclusion reliable.

### 8. Numeric scores and updating: what you can compare

#### First distinguish a hit from a useful forecast

Two forecasts can both contain the actual and still differ in usefulness. A
1–1,000-day interval is easier to hit than a 1–9-day interval, but communicates
much less. Conversely, an extremely narrow interval can miss badly.

**WIS means Weighted Interval Score.** It evaluates your median and both intervals
together: narrower intervals cost less, but missed outcomes add penalties. Lower
is better. It evaluates one resolved forecast; calibration still requires many.
The interval-score principle is described in
[Forecasting: Principles and Practice](https://otexts.com/fpp3/distaccuracy.html).

#### Worked score: Return to the repair

Keep `q05=1, q25=3, q50=5, q75=7, q95=9 days`. The actual is 6 days:

| Component | Calculation before weighting | Contribution to this model's WIS |
|---|---|---|
| Median error | Distance from 5 to 6 is 1 day | `1 / 5 = 0.20` |
| 50% interval | Width `7 − 3 = 4`; actual inside, so no miss penalty | `4 / 10 = 0.40` |
| 90% interval | Width `9 − 1 = 8`; actual inside, so no miss penalty | `8 / 50 = 0.16` |
| Total | Add the weighted contributions | **0.76 days** |

Those weights are fixed by Reckonsolve's five-quantile scoring contract. You do
not choose them. The score is not “76% accurate.”

Now suppose the actual is **12 days** instead. The median error is 7; the actual
is 5 days above the inner interval and 3 days above the outer interval. The fixed
miss-penalty rules make their interval scores `4 + 4 × 5 = 24` and
`8 + 20 × 3 = 68`. WIS becomes `7/5 + 24/10 + 68/50 = 5.16 days`.
The farther-out miss costs more. These individual contributions help you see
whether loss came from width, a displaced median, or missed tails.

#### Worked revision comparison

For the **same repair and actual of 6 days**, suppose the initial forecast was
`1, 3, 5, 7, 9` and the final eligible forecast was `2, 4, 6, 8, 10`:

- Initial WIS: **0.76 days**.
- Final WIS: `0/5 + 4/10 + 8/50 =` **0.56 days**.
- **Delta WIS = Initial − Final = +0.20 days**: final scored better in hindsight.

Here the widths stayed the same, but the median moved onto the actual. Ask what
evidence justified that move at the time. The result does not establish that
shifting forecasts upward is generally a good strategy.

For Adaptive, the score uses the last revision **strictly before** the earlier of effective
resolution and Deadline. Later revisions remain in history but do not improve
the score retrospectively. A correction to an incorrectly recorded actual or
effective time can legitimately change the score and comparison.

#### Read aggregate updating feedback without pooling unlike scores

Performance does **not** average raw WIS across unrelated Numeric questions, even
when their unit labels match. A 2-day error on a one-week repair and a 2-day error
on a ten-year project do not have the same practical meaning.

Instead, **Five-Quantile Updates — Initial versus Final** counts which direction
each eligible revised pair went. Suppose there are ten such pairs: six better,
two equal, two worse. The display shows **60% / 20% / 20%**. Four additional
unrevised predictions would be listed separately; they would not turn into ties
or change those percentages.

This counts directions, not sizes: six tiny gains could coexist with two large
losses. “Equal” means equal WIS, not necessarily identical forecasts. “Unrevised”
means the final scored revision is still revision 1, even if excluded later
revisions exist. Positive Delta WIS means better, negative means worse, zero tied.

**Action:** Inspect some better and worse pairs and their reasoning. Look for a
repeatable process issue—new evidence, overreaction, or ignored reference cases.
Neither a good WIS nor a high better-pair percentage tells you to revise more often.

#### What can I see for one prediction?

Yes—open a **resolved** prediction from Predictions (or another existing entry
point) and scroll to its resolution/scorecard area. Performance summarizes groups;
these scorecards describe that one prediction. There is no meaningful
single-prediction calibration curve: one observation cannot tell you whether your
stated probabilities are reliable over repeated forecasts.

| Model | Already displayed in Prediction Detail |
|---|---|
| Trajectory Binary | Effective Yes/No outcome, Trajectory Brier, final eligible probability and revision ID; expand **Score details** for Probability Scores (Initial/Final Brier), Updating (hold-initial/actual trajectory and gain), and Timing (Forecast/Neutral Weight) |
| Five-quantile Numeric | Effective actual value and scored five-percentile revision; expand **WIS Breakdown** for the interval/outcome graphic, Initial/Final/Delta WIS, median error and contribution, and each interval's exact range, outcome location, width, outside distance, interval score, and weighted contribution |

Binary **Forecast Weight** is that prediction's Active Forecast Fraction. It is
**not an average**. Its complement appears as Neutral Weight. The aggregate card
averages these per-prediction weights; the individual card does not.

The Numeric graphic uses one shared quantity scale for both scored intervals.
The thicker band distinguishes the inner 50% interval from the outer 90% interval;
thickness is not an extra probability or score. Each row labels its own endpoints
and median in matching text; tied values share a label and crowded labels stagger.
The vertical tick marks the median; the gold diamond marks the effective actual,
with its value labeled below on each row, including when it falls outside the
outer interval. A clear, separated actual shows only its number; crowded labels
add “actual” for clarity. If the actual equals an endpoint or median, their shared label
names both roles. Read exact endpoints and
values in the selectable text below. This shows the **final scored revision**,
not an excluded later forecast, and is not a calibration chart or a probability
density. Collapsed intervals remain visible as endpoint ticks. Hover metric
captions or values for their short definitions.

Both Adaptive scorecards identify excluded later revisions and corrected scoring
facts when applicable. If the outcome was fixed at or before the initial forecast,
they say **Not scored** with a reason instead of inventing a score. Open, Locked,
and Invalid predictions have no resolved-outcome scorecard. Older models are not loaded or converted into these scorecards.

**How to use the individual numbers:** For Binary, compare the actual trajectory
with holding the initial forecast and then read the revisions that changed it.
For Numeric, a positive signed median miss means actual was above your median;
the interval locations show which side missed. Use the WIS contributions to see
whether width or missed outcomes account for the loss, then inspect the reasoning.
An endpoint miss in one resolved question is a case to learn from, not proof that
all future intervals should change.

### 9. Older databases and retired models

The pre-v0.7 Binary and single-interval Numeric models are retired. They no longer have editors, scorecards, or Performance sections in this source version.

An archive containing any retired prediction is refused before it is changed—even if it also contains supported v0.7 predictions. The app does not convert forecasts, invent missing quantiles or exact times, erase history, or display only the supported subset. Keep the original database or backup and use a compatible earlier version to inspect it. A backup is not a conversion mechanism.

An archive containing only supported v0.7 predictions retains its existing revisions, times, corrections, and scores. Retiring old models does not change the mathematical meaning of either current model.

### 10. A short diagnostic checklist

Before deciding “I need to change my forecasting,” ask:

- Am I reading the intended model section and the intended filters?
- Is this a score, a calibration frequency, a timing fact, or a hindsight comparison?
- How many observations support this particular point—not just the whole screen?
- Could ties, correlated questions, or a different mix of subjects explain it?
- Are actual outcomes and effective resolution times recorded correctly?
- Can I describe one change to my **future process**, backed by reviewed examples?

Do not invalidate an honestly resolved prediction because it scored badly, change
its meaning after the outcome, or adjust effective time for a better result. Use
corrections only for genuine errors. Scores can legitimately change after those
audited corrections; reopening Performance alone must not change history.

Useful Postmortem template:

> I noticed [pattern] in [count and filtered group]. The sample is [limited / more
> informative], with [relevant uncertainty or ties]. In the underlying predictions,
> I found [specific reasoning issue]. Next time I will [one concrete habit]. I will
> reassess after more outcomes rather than adjusting to every new dot.

### 11. One-Shot Analytics

Read the **One-Shot** pair in Performance. The report-wide Tag scopes Binary and Numeric; the local Numeric Unit matches the exact saved label. `m` and `cm` are different, without conversion. All units can share calibration frequencies because each outcome is compared with its own forecast before the counts are combined.

Each answered One-Shot contributes once using the latest corrected forecast and answer.
Answer Pending and Invalid records contribute nothing. Saving the answer together
with the forecast or adding it later leads to the same summary. Missing, approximate, or
equal-minute reported times do not change the score or its weight. Correcting a copied
number can change the results; it does not add a second observation.

#### Binary: ordinary Brier and calibration

Mean Brier gives each answered Binary exercise equal weight; lower is better. For example,
an 80% Yes forecast scores **0.04** if the answer is Yes and **0.64** if it is No. Two
such exercises, one Yes and one No, have mean Brier **0.34**. Their 80–89% bin has count
**2**, mean forecast **80%**, and observed Yes **50%**. That is a very small sample,
so its uncertainty is wide.

The chart compares each occupied bin's mean forecast with its observed Yes frequency.
The table gives the counts and pointwise 95% Wilson ranges for observed Yes; see Section 7
for interpretation. Those ranges do not describe uncertainty in mean Brier. Empty bins
have count zero and no invented average or range. Read the bin counts even when the
overall answered count seems large.

#### Numeric: where answers land

Continuous-style and whole-number forecasts have separate panels. The five percentile
rows, inclusive 50%/90% interval balances, median ties, and Wilson ranges mean the same
as in Sections 6–7. For example, an answer exactly on q25 is inside the 50% interval;
one above q95 is above the 90% interval. Repeated upper-tail misses suggest reviewing
how you allowed for unusually large answers. With whole-number quantities, use the
strict/inclusive bands to understand ties before diagnosing bias.

Individual Prediction Detail still shows WIS. The aggregate view has no raw WIS average,
even after selecting one unit: differently sized questions can have very different
score scales. One-Shot has no forecast updating path, so there is no initial/final
comparison, Updating Gain, or time-weighted trajectory score here.

#### Make the collection useful

External notes rely on your own record of what you predicted before checking. Enter
misses as well as hits: selectively copying only memorable or successful exercises can
make calibration misleading. A large count cannot fix that selection bias, and related
questions may provide less independent evidence than their count suggests. Use tags to
compare meaningful topics, inspect individual records, and treat sparse groups as a
reason to collect more examples. Charts and text tables describe the same observations.

For your own analysis, CSV format 6 provides separate original/effective One-Shot files
and full correction history. Use the effective row once per answered, non-Invalid
Prediction; original rows and correction snapshots are history, not additional samples.
Follow the included README for exact values and later-answer replay. Reported wall
times do not select or weight observations. Use SQLite backup for application recovery.

The product specification governs [Adaptive](../product-spec.md#35-adaptive-forecasting-contract)
and [One-Shot](../product-spec.md#36-one-shot-prediction-contract) scoring. For practical guidance,
see [choosing an Adaptive Deadline](forecasting-guide.md#choose-an-adaptive-deadline)
and [One-Shot forecasting rules](forecasting-guide.md#one-shot-forecasting-rules).
For implementation boundaries, see [Architecture](../architecture.md).

## Back up and export

Settings groups appearance, Dates and Time, selectable database-location facts and local tools in one page. Each tool keeps its latest result beside it during that visit. Running another tool does not erase an earlier result; errors and destination paths remain selectable. Changing date order reformats a dated receipt without running its tool again. Leaving Settings clears these visit-local messages. The separate Last successful backup fact survives visits and app restarts. Choose folder and Move and restart are described under [Where data lives](#where-data-lives).

Use **Settings → Back Up Now** or the matching CLI for a verified SQLite backup. It preserves the complete current journal, corrections, tags, provenance and database settings. The separately verified pre-upgrade copy retains retired Saved View configurations. Keep recovery backups outside generated development/build directories.

**Export CSV Bundle** creates a format-6 ZIP with relational history and a data dictionary. It includes both modes, exact Numeric values, originals and complete corrections, including One-Shot source_action. Settings and search-index rows are excluded. CSV is for analysis, not restoration.

For recovery, close the app and matching CLI, preserve the current database, and restore a verified compatible SQLite backup to the active database path shown in Settings. After relocation, keep the fixed identity/location metadata; do not assume the original default path is still active. Reopen and check the archive; use Settings search repair if the derived index needs rebuilding. Do not restore CSV files as a database or replace stable data with test data.

## Where data lives

| Identity | Desktop / CLI | Bootstrap and original default database |
| --- | --- | --- |
| Stable | `reckonsolve` / `rsc` | `%LOCALAPPDATA%\Reckonsolve\reckonsolve.sqlite3` |
| Development | `reckonsolve-dev` / `rscd` | `%LOCALAPPDATA%\Reckonsolve Dev\reckonsolve.sqlite3` |

Each identity keeps its own fixed settings/bootstrap folder. `presentation.ini` stores window, appearance and date-format preferences outside canonical history and is excluded from backups/exports. Location/identity/move metadata is separate from that preference file, so clearing presentation preferences does not lose the journal location. GUI and CLI share the matching active journal directly; refresh/reopen after a CLI change. They do not sync across identities.

### Move your journal

In **Settings → Database location → Choose folder…**, select an unused folder on an unsynchronized local fixed NTFS drive. The review shows the complete current/new paths and where a verified complete recovery copy will be retained. Cancel changes no location. Close other matching Reckonsolve windows and CLI commands, then choose **Move and restart**.

Reckonsolve verifies the complete copy and restarts at a fresh Journal. Predictions, immutable history, tags, scores and database settings remain; appearance/window size are retained. Search, report filters/disclosures and drafts start fresh. Existing backups/exports elsewhere stay in place. The automatic move recovery copy is separate from the Last successful backup fact.

Keep the fixed bootstrap folder, recovery copies and old-location notices. Older builds do not follow the new location and cannot keep writing at the protected old path; use matching updated GUI/CLI builds. A move is not an open/switch-journal feature. Existing journals, earlier notices and reserved files are refused as destinations; select another unused folder. Linked, network/removable and unsupported drives or known cloud folders are refused. Avoid other synchronization services even when their folders are not detected automatically.

If interrupted, the updated desktop offers **Keep current location** while the source remains unprotected, or **Verify and finish move** after protection. Verification failure stops without selecting a copy. In the latter case, the old location may retain a read-only original alongside its notice. Do not remove protection, delete location records or create an empty replacement. Preserve all files if recovery stops; the message identifies the record/copies needed for recovery. CLI opening refuses a pending recovery and identifies its move record. Reopen the matching updated desktop to review recovery.

SQLite backups still preserve the complete journal, not host appearance/location configuration. Restoring a supported older backup at the active path follows the existing upgrade/review policy; an empty or unrelated existing file is refused. If bootstrap location information is lost or inconsistent, preserve it and the verified copies for recovery rather than initializing another journal.

Any pre-v0.7 Binary-final or interval-v1 Numeric record prevents an archive from opening in the current application, including v0.9.0. Mixed archives and missing, unknown, or mismatched identities are also refused before mutation. Nothing is converted or deleted; preserve the original for a compatible earlier version.
