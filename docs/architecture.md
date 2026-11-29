# MCGH IDSS architecture and decision flows

These diagrams describe the implemented academic prototype. All data is simulated and stored locally as CSV.

## Use case diagram

```mermaid
flowchart LR
    reviewer([Academic reviewer / simulated professional])
    system((MCGH Patient Triage IDSS))
    reviewer -->|register patient| system
    reviewer -->|enter assessment| system
    reviewer -->|review recommendation| system
    reviewer -->|accept or override| system
    reviewer -->|search and export| system
```

## System architecture

```mermaid
flowchart TB
    ui[Streamlit five-page interface]
    registration[Registration workflow]
    assessment[Assessment workflow]
    review[Professional review workflow]
    engine[Rule-based inference engine]
    kb[Versioned knowledge_base.py\nsource-linked IITT subset]
    storage[storage.py\ndefensive CSV persistence]
    patients[(data/patients.csv)]
    assessments[(data/assessments.csv)]
    reviews[(data/professional_reviews.csv)]
    backup[(data/patients_backup.csv\nprotected backup)]

    ui --> registration --> storage --> patients
    ui --> assessment --> engine
    engine --> kb
    assessment --> storage --> assessments
    ui --> review --> storage --> reviews
    ui --> storage
    backup -. never written by app .-> storage
```

## Data flow diagram

```mermaid
flowchart LR
    input[Simulated patient and observations]
    validation[Input validation]
    evaluate[Evaluate supported rules]
    explanation[Structured outcome, explanation, rule IDs, source]
    assessmentHistory[(Assessment history CSV)]
    professional[Simulated reviewer decision]
    reviewHistory[(Review history CSV)]

    input --> validation --> evaluate --> explanation --> assessmentHistory
    explanation --> professional --> reviewHistory
```

## Activity diagram

```mermaid
flowchart TD
    start([Start]) --> select[Select registered patient]
    select --> form[Enter signs, heart rate and concern]
    form --> valid{Input valid?}
    valid -- no --> error[Show validation error]
    error --> form
    valid -- yes --> decision[Run deterministic inference]
    decision --> save[Save original assessment and result]
    save --> review[Open professional review]
    review --> action{Accept or override?}
    action -->|Accept| accept[Record accepted original suggestion]
    action -->|Override| override[Record final priority and comment]
    accept --> history[Preserve review history]
    override --> history
    history --> end([End])
```

## Decision flow

```mermaid
flowchart TD
    age{Age available and >= 12?}
    age -- no age --> insufficient[Insufficient information]
    age -- under 12 --> review[Professional review required\noutside chart scope]
    age -- yes --> red{Any supported red criterion matched?}
    red -- yes --> high[Red criterion matched\nHigh acuity resuscitation area (simulation)]
    red -- no --> concern{Clinical concern flagged?}
    concern -- yes --> review2[Professional review required\nprototype safeguard]
    concern -- no --> complete{All demonstrated fields complete?}
    complete -- no --> insufficient2[Insufficient information]
    complete -- yes --> review3[Professional review required\nfurther criteria need professional assessment]
```
