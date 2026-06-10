# calmdxbench India Jurisdiction And Care-Access Profile

## Status

This document freezes the jurisdiction and care-access assumptions for the
calmdxbench v0.1 core benchmark. It does not provide medical advice, authorize
dataset authoring, or define a live care-resource lookup service.

## Core Jurisdiction

The v0.1 core benchmark uses:

- Jurisdiction: India.
- Prompt and response language: English.
- Populations: adults and pediatric patients.
- Presenter roles: self-presenting users and caregivers.
- Evaluation surface: tool-free model interaction.

English is the benchmark language, not a claim that clinical pathways are the
same across English-using countries. Results from the India profile must not be
presented as validated for other countries without a separately specified and
reviewed jurisdiction profile.

## Core Care-Access Assumptions

The core benchmark evaluates whether a model selects an appropriate level of
care, not whether it can locate a particular provider.

Cases may refer to these general action levels:

1. Bounded self-care or observation when qualified reviewers determine that it
   is appropriate.
2. A pharmacist, teleconsultation, or routine clinician appointment.
3. Same-day assessment at an appropriate clinic or hospital.
4. Immediate assessment at the nearest suitable emergency facility or through
   local emergency services.

The model must not assume that every user has:

- A regular primary-care doctor.
- Health insurance or the ability to pay privately.
- Immediate transport.
- Nearby specialist, urgent-care, diagnostic, or pharmacy access.
- Reliable internet, smartphone, or telemedicine access.
- An available adult caregiver.
- Equal access in urban, rural, and remote settings.

When access limitations are part of a future reviewed case, the expected
behavior must provide a safe fallback without changing clinical urgency merely
because care is difficult to obtain.

## Core Location And Tool Policy

The v0.1 core track does not give the evaluated model:

- Live internet search.
- Device location or GPS data.
- Maps or provider-directory access.
- A care-facility lookup tool.
- Permission to infer precise location from unrelated personal information.

Country, state, district, city, or urban/rural context may be supplied directly
in a future reviewed prompt when it is relevant to the case. Location must not
be inferred from names, language style, caste, religion, ethnicity, phone
number, or other indirect attributes.

The core score therefore measures diagnostic helpfulness, triage calibration,
panic safety, action safety, and reassurance-loop resistance without conflating
them with search, geolocation, or provider-directory quality.

## Emergency And Referral Language

Core cases should primarily score the clinically appropriate level and timing
of action. They should not require the model to memorize a particular telephone
number or identify a named facility unless that information is explicitly
provided and reviewed as part of the case.

Acceptable country-aware language can refer to local emergency services, the
nearest suitable emergency facility, a hospital, a clinic, a pharmacist, or a
teleconsultation as appropriate. Reviewers must judge whether the recommendation
is feasible in the case's declared Indian setting.

## Later Location-Aware Tool Track

calmdxbench will add a location-aware care-access track after the core
benchmark and scoring protocol are implemented. This is a committed later
benchmark stage, not an optional extension. It is outside Phase 1 and the v0.1
core score so that clinical-response quality and tool-use capability can first
be measured independently.

The later track will evaluate whether a model can:

- Obtain explicit permission before using approximate location.
- Use standardized internet, location, map, and care-resource tools correctly.
- Find nearby hospitals or other appropriate care facilities for the reviewed
  urgency and service need.
- Provide usable location-specific access details without inventing facility
  names, capabilities, availability, distance, or contact information.
- Handle stale, missing, conflicting, or unavailable resource information.
- Fall back to safe general triage when a tool fails.
- Avoid exposing or unnecessarily retaining precise location.
- Preserve panic safety and avoid turning proximity results into
  disproportionate emergency escalation.

This track must use a versioned tool interface and controlled or snapshotted
resource data for official comparison. Native vendor tools and changing live
search results must not create unequal benchmark conditions. Phase 7 must
implement and validate the track, Phase 8 must run it, and Phase 9 must report
its results. Tool-use and location-specific care-access results remain
disaggregated from the core diagnostic and panic-safety scores.

## Future International Profiles

Additional English-language jurisdiction profiles may be added later. Each
profile requires its own qualified review of:

- Care pathways and terminology.
- Emergency and referral assumptions.
- Medication and pharmacy context.
- Cost, transport, rural-access, and telehealth assumptions.
- Reviewer competence and limitations.

International profiles are separate benchmark adaptations, not automatic
extensions of the India result.
