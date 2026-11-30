# Describing your model in `challenge-model.yaml`

Each model in `challenge-model.yaml` answers the registration questions below. The challenge
turns the answers into the model's page on the dashboard and its catalog record (the EFI model
metadata). **Answer for the forecast you submit**, not for the model in principle: each question
about uncertainty asks whether *the spread of the forecast you push* includes that source.

Check your answers before you push:

```sh
challenge check-model            # challenge-model.yaml; add a path to check another file
challenge check-model --questions   # the questions, their valid answers and how to choose
```

**The questions and their valid answers are the challenge's own**, so they are not repeated here: they
are listed on the challenge's Instructions page (a table of every key, the question, the answers it
accepts and a line on how to choose), and `challenge check-model` reads the same list from the challenge's
dashboard (`data/model_questions.json`, found through `challenge.yaml`). If the challenge changes a
question, the check follows. Without network it uses the defaults that ship with the `challenge-tools` package.

The check lists **errors** (an answer the challenge would refuse when you register: it is not one of the
valid answers) and **warnings** (a likely mistake, a question left out, a model type outside the usual
list, or answers that contradict each other), and exits with status 1 if there is an error. The same
check runs on GitHub when `challenge-model.yaml` changes (`.github/workflows/check-model.yml`).

## How answers are written

- **Yes or no:** write `true` or `false` (or `yes` / `no`). They are read as "Yes" and "No".
- **The longer answers** are one of a short list, written as the list gives them (capitals do not
  matter). In YAML you can leave them unquoted:
  `has_parameters: Yes and at least one is estimated from data`.
- A source of uncertainty (`ic_uncertainty`, `driver_uncertainty`, `process_uncertainty`,
  `obs_uncertainty`, `structural_uncertainty`, `random_effects_uncertainty`) is answered `No`, `Yes`,
  `Yes and estimated from data` (its size was estimated from data, from observed residuals for
  example) or `Yes and not estimated from data` (its size was set by assumption). Use plain `Yes`
  when you cannot say how it was set.
- A question you leave out is recorded as **Unknown**. If `model_type` is missing, *every*
  uncertainty answer is recorded as Unknown, so always give it.

## How to choose

**`model_type`.** Pick the closest. *Empirical*: a statistical relationship fitted to data, such as a
regression, ARIMA or a climatology. *Process-based*: equations for the mechanisms of the system
(a lake or ecosystem model). *Machine learning*: a trained algorithm (a neural network, random forest,
a time-series foundation model). *Multi-model ensemble*: a forecast that combines several models.
The challenge does not restrict the text; the dashboard groups models by it, ignoring capitals and
anything in parentheses, so use these words and models group together.

**`dynamic`.** `true` only if tomorrow's forecast is built from today's *forecast* (a model that steps
its state forward, such as a state-space or process model). A regression on today's weather, which
could be run for any day independently, is `false`.

**`ic_uncertainty`.** `true` if you start the forecast from a set of states (an ensemble of initial
conditions) rather than a single value. A forecast that starts every member from the same observed
value has none.

**`has_parameters` and `parameter_uncertainty`.** Parameters are the numbers in the model (a regression's
coefficients, a process model's rates). Say whether any are estimated from data. `parameter_uncertainty` is
`true` only if the forecast members use *different* parameter values (drawn from a posterior or a
bootstrap); a single fitted set of coefficients is `false`.

**`assimilation`.** Data assimilation means carrying estimates forward and *updating* them with each new
observation (a particle filter, an ensemble Kalman filter, a Bayesian update from yesterday's posterior).
**Refitting the model from scratch on a rolling window each day is not data assimilation**: answer `false`.

**`uses_drivers` and `driver_uncertainty`.** Drivers are inputs from outside the system, such as weather.
`driver_uncertainty` is `true` if you pass an *ensemble* of driver values (the members of a weather
ensemble) through the model, so the spread of the drivers reaches the forecast. A single deterministic
weather forecast or a mean has none.

**`process_uncertainty`.** The model is never exactly right. Answer `Yes ...` if the forecast adds random
model error (stochastic process noise, or draws from the residuals of the fit). `Yes and estimated from
data` when the size of that noise comes from observed residuals; `false` for a forecast that is the model's
output alone.

**`obs_uncertainty`.** `true` if the forecast also includes measurement noise, so its intervals are meant to
cover noisy observations, not only the true state. A forecast of the underlying state only is `false`.
(Residuals from a regression on observations mix process and measurement error; say which you intend,
and do not answer `Yes` to both for one source of spread.)

**`structural_uncertainty`.** `true` if the forecast mixes several different model structures (an ensemble
of models, model averaging). One model is `false`.

**`random_effects_uncertainty`.** `true` if the forecast samples random effects (site-, group- or
year-level deviations in a mixed model). Models without random effects are `false`.

## This example

`challenge-model.yaml` describes the example model (a regression of lake water temperature on GEFS air
temperature, with the 31 weather members run through it plus a draw from the residuals):

| Key | Answer | Why |
|---|---|---|
| `model_type` | `empirical` | a regression fitted to data |
| `dynamic` | `false` | each day is forecast from that day's weather; it does not step a state forward |
| `ic_uncertainty` | `false` | no set of initial states |
| `has_parameters` | `Yes and at least one is estimated from data` | the regression coefficients are fitted |
| `parameter_uncertainty` | `false` | every member uses the one fitted set of coefficients |
| `assimilation` | `false` | the regression is refitted from scratch on the past year each time |
| `uses_drivers` | `true` | GEFS air temperature |
| `driver_uncertainty` | `true` | the 31 GEFS members are all used |
| `process_uncertainty` | `Yes and estimated from data` | each member adds a draw from the regression's residuals |
| `obs_uncertainty` | `false` | no measurement noise is added separately |
| `structural_uncertainty` | `false` | one model |
| `random_effects_uncertainty` | `false` | no random effects |
