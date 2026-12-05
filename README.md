# Aftercare Agent

Voice-first aftercare for procedural medicine. Team 4, Health Frontier NYC Hackathon, Dec 4-5, 2026.

> Principle: **AI proposes, rules decide.** The AI converses and extracts structured answers. A physician-written, deterministic rule engine decides who gets a human and how fast. The AI never diagnoses and cannot lower an escalation level.

## The problem
[2-3 sentences, Jane. No statistic unless sourced.]

## What it does
1. Calls a patient after a procedure (demo: injectable filler) and asks protocol questions.
2. Extracts structured answers with confidence.
3. Applies physician-written rules to set a level (L0 routine to L4 emergency).
4. Sends the clinician an alert: headline, rules that fired, SOAP summary.
5. Scores itself live on all 32 clinician-reviewed synthetic scenarios, including two where the patient talks the agent down.
6. Shows rule-pack provenance on every alert, a clinician-facing to-confirm list, and a clinician-override log that never changes the rule level.

## What we built at the event (fill in as you go)
- [ ] Voice call loop (ElevenLabs): [who, what]
- [ ] Structured extraction with confidence: [who, what]
- [ ] Rule engine that loads the protocol JSON: [who, what]
- [ ] Clinician alert page: [who, what]
- [ ] Eval scoreboard: [who, what]
- [ ] Skin-tone row on the scoreboard: [done or not]
- [ ] Missed-call escalation ladder: [done or not]
- [ ] Laser and post-Mohs packs loaded into the same engine: [done or not]
- [ ] Photo step (vision description with uncertainty, never a diagnosis): [done or not]
- [ ] Close the loop (clinician action relayed to patient, outcome logged): [done or not]
- [ ] Practice dashboard: [done or not]
- [ ] Runtime monitor (blocks diagnostic language): [done or not]
- [ ] Wearable trend signal and trend-aware escalation (mocked data): [done or not]
- [ ] LLM-simulated patients: [done or not]
- [ ] De-identified adverse-event export (demo of the data layer, no photos): [done or not]

## What was prepared before the event
Clinical content only, written by Dr. Jane Yoo before kickoff with AI assistance: protocol definitions (`filler_pack.json`, `laser_pack.json`, `mohs_pack.json`), 32 test scenarios (`scenarios.json`; S01 to S20 core, S21 to S32 stress set), the interface contract (`interface_contract.json`), emergency script, and pitch material. The agent's system prompt and all application code were written at the event (AI-assisted where noted below). No application code was written before the event. [Confirm this is true before submitting.]

## AI and partner tools used
- ElevenLabs agents (voice conversation, data collection; the demo call is a simulated browser call, no real telephony): [what for]. The agent's system prompt was drafted by Claude and edited by [name].
- LLM(s): [which, for what]
- Devin (Cognition): [which tasks and folders it wrote; each pull request was reviewed by an engineer and had to pass the scenario tests]
- Other AI coding assistants: [which, and which parts they wrote]
- Modal: [used for parallel simulated-patient runs, or not used]
- Other sponsor tools: [none / list]

## Safety and limits
- All data is synthetic. No real patient information.
- This is a prototype and has **not** been clinically validated. The scoreboard is scenario testing on synthetic cases.
- The protocol rules were reviewed and approved by Dr. Jane Yoo on Dec 4, 2026 for this prototype only. They are not clinically validated and are not for use with real patients.
- No regulatory determination has been made (FDA, state telephone, call-recording and telehealth rules); no real calls were placed.
- Skin tone: color is unreliable across skin tones, so the agent asks for a comparison with the untreated side and pairs color with pain and temperature. No published study on recognition by skin tone was found; this is a design choice, not a finding.

## Privacy: HIPAA-ready by design (not HIPAA compliant)
A real deployment needs business associate agreements with every vendor that touches patient information, encryption, access control and audit logs. ElevenLabs documents BAAs and Zero Retention Mode for Enterprise customers; our hackathon tier does not include them.

## Run it
[Setup, env vars, `run eval` command. Do not commit API keys.]

## Results
[Paste scoreboard: missed-critical rate, over-escalation rate, skin-tone row. Say how many scenarios were run.]

## Team
Jane Yoo, MD, MPP (clinical lead) · Frank Yu · Forrest Pan
