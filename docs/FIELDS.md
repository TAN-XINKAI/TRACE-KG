# Clinical columns in model order

Generated from [the cohort specifications](../configs). The first block enters the history encoder. The second includes tests, biomarkers and other structured measurements. A dash means no extra field-specific missing code. See [preprocessing](DATA.md) for the shared rules. Codes and spelling refer to the aligned export.

## ADNI

| # | Field | Block | Type | Additional missing codes | Category map |
|---:|---|---|---|---|---|
| 1 | `age` | History | continuous | – | – |
| 2 | `gender` | History | categorical | – | – |
| 3 | `education` | History | continuous | – | – |
| 4 | `hispanic` | History | categorical | – | – |
| 5 | `race` | History | categorical | – | mix → 5 |
| 6 | `his_CVHATT` | History | categorical | – | – |
| 7 | `his_PSYCDIS` | History | categorical | – | – |
| 8 | `his_Alcohol` | History | categorical | – | – |
| 9 | `his_SMOKYRS` | History | continuous | – | – |
| 10 | `his_PACKSPER` | History | continuous | – | – |
| 11 | `his_NACCFAM` | History | categorical | – | – |
| 12 | `his_CBSTROKE` | History | categorical | – | – |
| 13 | `his_HYPERTEN` | History | categorical | – | – |
| 14 | `his_DEPOTHR` | History | categorical | – | – |
| 15 | `apoe` | Tests | categorical | – | – |
| 16 | `mmse` | Tests | ordered_score | – | – |
| 17 | `cdr` | Tests | ordered_score | – | – |
| 18 | `cdrSum` | Tests | ordered_score | – | – |
| 19 | `gds` | Tests | ordered_score | – | – |
| 20 | `moca` | Tests | ordered_score | – | – |
| 21 | `trailA` | Tests | continuous | – | – |
| 22 | `trailB` | Tests | continuous | – | – |
| 23 | `lm_imm` | Tests | ordered_score | – | – |
| 24 | `lm_del` | Tests | ordered_score | – | – |
| 25 | `boston` | Tests | ordered_score | – | – |
| 26 | `animal` | Tests | ordered_score | – | – |
| 27 | `vege` | Tests | ordered_score | – | – |
| 28 | `digitB` | Tests | ordered_score | – | – |
| 29 | `digitBL` | Tests | ordered_score | – | – |
| 30 | `digitF` | Tests | ordered_score | – | – |
| 31 | `digitFL` | Tests | ordered_score | – | – |
| 32 | `npiq_DEL` | Tests | ordered_score | – | – |
| 33 | `npiq_HALL` | Tests | ordered_score | – | – |
| 34 | `npiq_AGIT` | Tests | ordered_score | – | – |
| 35 | `npiq_DEPD` | Tests | ordered_score | – | – |
| 36 | `npiq_ANX` | Tests | ordered_score | – | – |
| 37 | `npiq_ELAT` | Tests | ordered_score | – | – |
| 38 | `npiq_APA` | Tests | ordered_score | – | – |
| 39 | `npiq_DISN` | Tests | ordered_score | – | – |
| 40 | `npiq_IRR` | Tests | ordered_score | – | – |
| 41 | `npiq_MOT` | Tests | ordered_score | – | – |
| 42 | `npiq_NITE` | Tests | ordered_score | – | – |
| 43 | `npiq_APP` | Tests | ordered_score | – | – |
| 44 | `faq_BILLS` | Tests | ordered_score | – | – |
| 45 | `faq_TAXES` | Tests | ordered_score | – | – |
| 46 | `faq_SHOPPING` | Tests | ordered_score | – | – |
| 47 | `faq_GAMES` | Tests | ordered_score | – | – |
| 48 | `faq_STOVE` | Tests | ordered_score | – | – |
| 49 | `faq_MEALPREP` | Tests | ordered_score | – | – |
| 50 | `faq_EVENTS` | Tests | ordered_score | – | – |
| 51 | `faq_PAYATTN` | Tests | ordered_score | – | – |
| 52 | `faq_REMDATES` | Tests | ordered_score | – | – |
| 53 | `faq_TRAVEL` | Tests | ordered_score | – | – |

**Candidate entities** (30). APOE, APP, Agitation, Alcoholism, Alzheimer disease, Anxiety, Apathy, Aphasia, Cognitive impairment, Delusions, Dementia, Depressivity, Disinhibition, Euphoria, Hallucinations, Impaired executive functioning, Irritability, MAPT, Memory impairment, PSEN1, PSEN2, Poor appetite, Restlessness, Short attention span, Sleep disturbance, TREM2, cerebral infarction, hypertension, mental disorder, myocardial infarction.

## AIBL

| # | Field | Block | Type | Additional missing codes | Category map |
|---:|---|---|---|---|---|
| 1 | `age` | History | continuous | – | – |
| 2 | `gender` | History | categorical | – | – |
| 3 | `apoe` | Tests | categorical | – | – |
| 4 | `mmse` | Tests | ordered_score | – | – |
| 5 | `cdr` | Tests | ordered_score | – | – |
| 6 | `lm_imm` | Tests | ordered_score | – | – |
| 7 | `lm_del` | Tests | ordered_score | – | – |

**Candidate entities** (12). APOE, APP, Alzheimer disease, Cognitive impairment, Dementia, GFAP, MAPT, Memory impairment, NEFL, PSEN1, PSEN2, TREM2.

## NACC

| # | Field | Block | Type | Additional missing codes | Category map |
|---:|---|---|---|---|---|
| 1 | `age` | History | continuous | – | – |
| 2 | `gender` | History | categorical | – | – |
| 3 | `education` | History | continuous | – | – |
| 4 | `hispanic` | History | categorical | – | – |
| 5 | `race` | History | categorical | – | – |
| 6 | `his_PRIMLANG` | History | categorical | – | – |
| 7 | `his_HANDED` | History | categorical | – | – |
| 8 | `his_LIVSIT` | History | categorical | – | – |
| 9 | `his_INDEPEND` | History | categorical | – | – |
| 10 | `his_RESIDENC` | History | categorical | – | – |
| 11 | `his_MARISTAT` | History | categorical | – | – |
| 12 | `his_INRELTO` | History | categorical | – | – |
| 13 | `his_NACCFAM` | History | categorical | – | – |
| 14 | `his_NACCNREX` | History | categorical | – | – |
| 15 | `his_CVHATT` | History | categorical | 9 | – |
| 16 | `his_CVAFIB` | History | categorical | 9 | – |
| 17 | `his_CVANGIO` | History | categorical | 9 | – |
| 18 | `his_CVBYPASS` | History | categorical | 9 | – |
| 19 | `his_CVPACE` | History | categorical | 9 | – |
| 20 | `his_CVPACDEF` | History | categorical | 9 | – |
| 21 | `his_CVCHF` | History | categorical | 9 | – |
| 22 | `his_CVOTHR` | History | categorical | 9 | – |
| 23 | `his_CBSTROKE` | History | categorical | 9 | – |
| 24 | `his_CBTIA` | History | categorical | 9 | – |
| 25 | `his_SEIZURES` | History | categorical | 9 | – |
| 26 | `his_TBI` | History | categorical | – | – |
| 27 | `his_TBIBRIEF` | History | categorical | – | – |
| 28 | `his_TBIEXTEN` | History | categorical | – | – |
| 29 | `his_TBIWOLOS` | History | categorical | – | – |
| 30 | `his_TRAUMBRF` | History | categorical | – | – |
| 31 | `his_TRAUMEXT` | History | categorical | – | – |
| 32 | `his_TRAUMCHR` | History | categorical | – | – |
| 33 | `his_HYPERTEN` | History | categorical | 9 | – |
| 34 | `his_HYPERCHO` | History | categorical | 9 | – |
| 35 | `his_DIABETES` | History | categorical | 9 | – |
| 36 | `his_B12DEF` | History | categorical | 9 | – |
| 37 | `his_THYROID` | History | categorical | 9 | – |
| 38 | `his_INCONTU` | History | categorical | – | – |
| 39 | `his_INCONTF` | History | categorical | – | – |
| 40 | `his_DEP2YRS` | History | categorical | – | – |
| 41 | `his_DEPOTHR` | History | categorical | – | – |
| 42 | `his_PSYCDIS` | History | categorical | 9 | – |
| 43 | `his_NPSYDEV` | History | categorical | – | – |
| 44 | `his_OCD` | History | categorical | – | – |
| 45 | `his_ANXIETY` | History | categorical | – | – |
| 46 | `his_SCHIZ` | History | categorical | – | – |
| 47 | `his_BIPOLAR` | History | categorical | – | – |
| 48 | `his_PTSD` | History | categorical | – | – |
| 49 | `his_ALCOHOL` | History | categorical | 9 | – |
| 50 | `his_TOBAC100` | History | categorical | – | – |
| 51 | `his_SMOKYRS` | History | continuous | 99 | – |
| 52 | `his_PACKSPER` | History | ordered_category | 9 | – |
| 53 | `his_ABUSOTHR` | History | categorical | – | – |
| 54 | `apoe` | Tests | categorical | – | – |
| 55 | `boston` | Tests | ordered_score | – | – |
| 56 | `digitB` | Tests | ordered_score | – | – |
| 57 | `digitBL` | Tests | ordered_score | – | – |
| 58 | `digitF` | Tests | ordered_score | – | – |
| 59 | `digitFL` | Tests | ordered_score | – | – |
| 60 | `animal` | Tests | ordered_score | – | – |
| 61 | `Fwords` | Tests | ordered_score | – | – |
| 62 | `gds` | Tests | ordered_score | 88 | – |
| 63 | `lm_imm` | Tests | ordered_score | – | – |
| 64 | `lm_del` | Tests | ordered_score | – | – |
| 65 | `lm_memtime` | Tests | ordered_score | – | – |
| 66 | `craft_imm` | Tests | ordered_score | – | – |
| 67 | `craft_del` | Tests | ordered_score | – | – |
| 68 | `mint` | Tests | ordered_score | – | – |
| 69 | `numberB` | Tests | ordered_score | – | – |
| 70 | `numberBL` | Tests | ordered_score | – | – |
| 71 | `numberF` | Tests | ordered_score | – | – |
| 72 | `numberFL` | Tests | ordered_score | – | – |
| 73 | `trailA` | Tests | continuous | – | – |
| 74 | `trailB` | Tests | continuous | – | – |
| 75 | `npiq_DEL` | Tests | ordered_score | 9 | – |
| 76 | `npiq_HALL` | Tests | ordered_score | 9 | – |
| 77 | `npiq_AGIT` | Tests | ordered_score | 9 | – |
| 78 | `npiq_DEPD` | Tests | ordered_score | 9 | – |
| 79 | `npiq_ANX` | Tests | ordered_score | 9 | – |
| 80 | `npiq_ELAT` | Tests | ordered_score | 9 | – |
| 81 | `npiq_APA` | Tests | ordered_score | 9 | – |
| 82 | `npiq_DISN` | Tests | ordered_score | 9 | – |
| 83 | `npiq_IRR` | Tests | ordered_score | 9 | – |
| 84 | `npiq_MOT` | Tests | ordered_score | 9 | – |
| 85 | `npiq_NITE` | Tests | ordered_score | 9 | – |
| 86 | `npiq_APP` | Tests | ordered_score | 9 | – |
| 87 | `faq_BILLS` | Tests | ordered_score | 8, 9 | – |
| 88 | `faq_TAXES` | Tests | ordered_score | 8, 9 | – |
| 89 | `faq_SHOPPING` | Tests | ordered_score | 8, 9 | – |
| 90 | `faq_GAMES` | Tests | ordered_score | 8, 9 | – |
| 91 | `faq_STOVE` | Tests | ordered_score | 8, 9 | – |
| 92 | `faq_MEALPREP` | Tests | ordered_score | 8, 9 | – |
| 93 | `faq_EVENTS` | Tests | ordered_score | 8, 9 | – |
| 94 | `faq_PAYATTN` | Tests | ordered_score | 8, 9 | – |
| 95 | `faq_REMDATES` | Tests | ordered_score | 8, 9 | – |
| 96 | `faq_TRAVEL` | Tests | ordered_score | 8, 9 | – |

**Candidate entities** (42). APOE, APP, Agitation, Alcoholism, Alzheimer disease, Anxiety, Apathy, Aphasia, Cognitive impairment, Delusions, Dementia, Depressivity, Disinhibition, Euphoria, Hallucinations, Hypercholesterolemia, Impaired executive functioning, Irritability, MAPT, Memory impairment, PSEN1, PSEN2, Poor appetite, Restlessness, Seizure, Short attention span, Sleep disturbance, TREM2, atrial fibrillation (disease), bipolar disorder, cerebral infarction, heart failure, hypertension, hypothyroidism, mental disorder, myocardial infarction, obsessive-compulsive disorder, post-traumatic stress disorder, schizophrenia, transient ischemic attack (disease), type 2 diabetes mellitus, vitamin B12 deficiency.
