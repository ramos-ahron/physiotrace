<div align="center">

# PhysioTrace

Check physio reps in the browser, count the good ones, and send the unclear ones to the therapist.

![License: MIT](https://img.shields.io/badge/license-MIT-335e49)
![Next.js 16](https://img.shields.io/badge/frontend-Next.js%2016-213a31)
![Python 3.12](https://img.shields.io/badge/backend-FastAPI%20%7C%20Python%203.12-213a31)
![Pose tracking in the browser](https://img.shields.io/badge/pose-MediaPipe%20in%20browser-9a4f36)

[Run it locally](#run-it-locally) · [How it works](#how-it-works) · [Setup guide](docs/setup.md) · [Architecture](docs/architecture.md) · [Design decisions](docs/decisions.md)

<img src="docs/images/patient-session.png" alt="A patient session with the camera feed, skeleton overlay and the depth gauge showing the target band" width="820">

2nd place overall and winner of the [Entire](https://entire.com/about/company) category at Hack the Change 2026.

<img src="docs/images/award.webp" alt="The four team members smiling behind three stacked projector boxes, holding teal lily-pad desk mats, with the Hack the Change trophy on top" width="620">

</div>

## Highlights

PhysioTrace watches a patient do a prescribed exercise through the browser camera and judges every rep.
Pose tracking runs in the browser with MediaPipe [[1]](#references), and the video stays on the patient's device.
A versioned rule classifier (`rules-1.2.0`) labels each rep `correct`, `incorrect` or `inconclusive` from joint angles and tracking confidence.
Correct reps are counted, incorrect reps are replayed with a skeleton and a cue, and inconclusive reps go to the assigned therapist.
Therapists label reps, write feedback, and add their own exercises from a demo video that a template fitter (`template-1.1.0`) learns.
No neural network has been trained, and MediaPipe's pose model is the only pretrained model in the project.

## Contents

- [Why it matters](#why-it-matters)
- [How it works](#how-it-works)
- [Screenshots](#screenshots)
- [Design choices](#design-choices)
- [Limitations](#limitations)
- [Run it locally](#run-it-locally)
- [Tests](#tests)
- [Project layout](#project-layout)
- [Roadmap](#roadmap)
- [Team](#team)
- [References](#references)
- [License](#license)

## Why it matters

Patients do their home exercises between appointments with nobody checking their form, and in Alberta those gaps can be long.
In 2023 the median wait from a GP referral to treatment by a specialist was 33.5 weeks in Alberta, against 27.7 weeks across Canada [[2]](#references).

<p align="center"><img src="docs/diagrams/wait-times.svg" alt="Bar chart of the 2023 median wait from GP referral to specialist treatment: Alberta 33.5 weeks, Canada 27.7 weeks" width="760"></p>

The chart covers specialist care in general, not physiotherapy alone, and it does not measure how many patients exercise without feedback.
PhysioTrace lets a therapist see home practice between visits, and they only review the reps the rules can't judge.

Dave does his squats in the living room.
PhysioTrace counts the good reps, replays the ones that need adjusting, and sends the unclear ones to his therapist.

## How it works

<p align="center"><img src="docs/diagrams/architecture.svg" alt="The browser extracts pose keypoints with MediaPipe and classifies reps with rules, the FastAPI service re-checks reps and stores care data in Supabase, and an offline worker fits custom exercise templates" width="900"></p>

1. MediaPipe Pose Landmarker turns each camera frame into body keypoints in the browser.
2. A state machine for each exercise splits the keypoint stream into reps using joint-angle thresholds.
3. The classifier returns `correct`, `incorrect`, or `inconclusive` with a confidence score. The API runs the same rules again on the keypoints before it saves a rep.
4. The rep is routed by that label and the confidence threshold on the patient's plan:

<p align="center"><img src="docs/diagrams/rep-routing.svg" alt="A correct rep is counted, an incorrect rep is replayed with a skeleton and cue, and an uncertain rep goes to the therapist, whose label and feedback reach the patient feed" width="900"></p>

The diagram shows the three routes and the therapist's feedback loop.
It does not show how often each route is taken, because no study of real patients has been run.

Therapists can also add their own exercises.
The worker in `ml/worker.py` runs outside the API, so no training ever happens inside a request:

<p align="center"><img src="docs/diagrams/custom-exercise.svg" alt="A therapist uploads or records and trims a demo, the browser extracts pose keypoints, the exercise is queued, and an offline worker fits a template model and marks it ready or failed" width="900"></p>

| Part | What it is | Version |
| --- | --- | --- |
| Rule classifier | Joint-angle ranges for the squat and standing shoulder abduction | `rules-1.2.0` |
| Template fitter | Fits a custom exercise from a therapist's demo video | `template-1.1.0` |
| Pose model | MediaPipe Pose Landmarker, full model, in the browser | pretrained, not trained here |

## Screenshots

|                                                                                         |                                                                                      |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| ![Landing page](docs/images/landing.png)                                                | ![Patient session with the movement gauge](docs/images/patient-session.png)          |
| Landing page                                                                            | Live session with the depth gauge and its target band                                |
| ![Incorrect rep replayed with a skeleton overlay](docs/images/incorrect-rep-replay.png) | ![Therapist review queue](docs/images/therapist-review.png)                          |
| An incorrect rep, replayed with a skeleton and a cue                                    | Therapist review queue with the flagged rep                                          |
| ![Patient feedback feed](docs/images/patient-feedback.png)                              | ![Adding a custom exercise and trimming the demo](docs/images/add-exercise-trim.png) |
| Therapist feedback in the patient's feed                                                | Adding an exercise and trimming its demo video                                       |

<p align="center"><img src="docs/images/patient-session-mobile.png" alt="Patient session on a phone" width="260"></p>

The screenshots come from the demo's simulated reps.
The trim screen shows the browser's fake test camera, not a person.

## Design choices

- The classifiers only see pose keypoint sequences. Camera frames are never sent anywhere for classification.
- Video stays on the device. Each rep's clip is kept in the browser's IndexedDB for the patient's own history, and a clip is uploaded only when the rep is uncertain and the patient has turned on review consent. Training consent is a separate setting. It's off by default and doesn't start any training.
- The rule baseline and the template model implement the same `RepClassifier` contract (`frontend/src/features/physio/engine.ts`, mirrored in `backend/app/physio.py`), so a trained model can replace them later without changes elsewhere.
- Every care table in Postgres has row-level security. A therapist sees only the patients assigned to them, and admins manage accounts without access to clinical records.
- The app tells patients to stop if they feel pain and says it supports a therapist's care.

<details>
<summary><b>Accessibility for older patients</b></summary>
<br>

The interface is built for patients in their 60s and older.
Body text is at least 16px, buttons are 44px tall, and each screen has one obvious next step.
We computed the contrast ratio of the text and background pairs in the palette (`frontend/src/app/globals.css`) against WCAG 2.2 AA [[3]](#references).
The lowest text pair is the danger text on its tinted background at 4.98:1.
Input borders on the white surface reach 3.06:1 and the focus ring reaches 4.57:1 on white, both above the 3:1 needed for interface components.
The values and their use are listed in `frontend/DESIGN.md`.

</details>

## Limitations

| Limit | What it means |
| --- | --- |
| Rule ranges are prototype values | The joint-angle ranges have not been validated by a clinician, so the app supports a therapist's care and does not replace it. |
| Two built-in exercises | Only the bodyweight squat and standing shoulder abduction ship with rules. Others come from a therapist's demo video. |
| No trained neural network | No YouTube or scraped data was used and no public rehab dataset was downloaded (see [docs/decisions.md](docs/decisions.md)). |
| Demo reps are simulated | The `/demo` screens and the screenshots use generated reps, not a patient study. |
| Wait-time figure is general | The Alberta and Canada medians cover all specialist care, so they motivate the problem and do not measure physiotherapy waits. |
| Browser video support varies | Clip recording relies on MediaRecorder. Where it is missing, the pose replay is still available. |

## Run it locally

> [!NOTE]
> Supabase is optional.
> The landing page and `/demo` work with blank keys, and the demo uploads nothing.

You need Node.js 24 and [uv](https://docs.astral.sh/uv/).

```mermaid
flowchart LR
    A[Copy .env.example to .env] --> B[Install frontend]
    B --> C[Start API on 8000]
    C --> D[Start web app on 3000]
    D --> E[Open /demo]
```

macOS or Linux:

```bash
cp -n .env.example .env
./scripts/dev.sh
```

Windows (PowerShell): install the frontend once, then run the API and the web app in two terminals.

```powershell
npm ci --prefix frontend
```

```powershell
.\scripts\backend.ps1
```

```powershell
.\scripts\frontend.ps1
```

Then open <http://127.0.0.1:3000/demo>.
The demo stores its data in your browser until you press Clear demo data.

Connecting Supabase, Google sign-in, admins, the exercise trainer, the AI assistant, and the optional CUDA/MLX setup are covered in [docs/setup.md](docs/setup.md).
Production deployment is in [docs/deployment.md](docs/deployment.md).

## Tests

```bash
cd frontend && npm run typecheck && npm test && npm run build
cd backend && uv run pytest
```

The frontend tests use Node's built-in runner and cover the exercise state machines, confidence routing, the template fitter, trimming, and setup prompts.
The backend tests cover auth, role checks, rep submission, reviews, custom exercises, admin routes, and the template fitter.
The TypeScript and Python template fitters are checked against the same fixtures in `ml/fixtures/`.
The row-level security checks run against a throwaway PGlite database ([docs/verification.md](docs/verification.md#run-the-database-checks)).
CI runs all of the commands above on every push and pull request ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

## Project layout

```text
.
├── frontend/             Next.js 16 app (Vercel)
│   ├── src/app/          thin route pages: /, /demo, /dashboard, /login, /signup
│   ├── src/features/     physio (patient + therapist UI, engine), auth, ai, ui
│   ├── src/lib/          Supabase clients and API helper
│   └── scripts/          prepare-pose.mjs (MediaPipe assets)
├── backend/              FastAPI app (Fly)
│   ├── app/              routers, auth, rule classifier, template classifier
│   ├── supabase/         migrations, RLS, admin SQL
│   └── tests/            pytest
├── ml/                   offline template fitter, worker, shared fixtures
├── scripts/              dev, worker, push-env, worktree helpers
├── docs/                 setup, deployment, architecture, decisions, diagrams, images
├── AGENTS.md             project brief for coding agents (CLAUDE.md points here)
└── CONTRIBUTING.md       coding standards
```

## Roadmap

- [ ] Train a classifier on public rehab datasets with correct and incorrect labels (UI-PRMD, KIMORE, after checking their licenses), plus therapist-labelled clips from patients who gave training consent. It would plug in behind the same classifier interface.
- [ ] A standard exercise library beyond the bodyweight squat and standing shoulder abduction.
- [ ] Clinical validation of the rule ranges with a therapist.
- [ ] A pilot with a physiotherapy clinic in Calgary.

## Team

| Name |
| --- |
| Ahron Ramos |
| Ben Bui |
| Ethan De La Cruz |
| Yiming (Harry) Jin |

## References

1. Google. MediaPipe Pose Landmarker. <https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker>
2. Fraser Institute. _Waiting Your Turn: Wait Times for Health Care in Canada, 2023_. <https://www.fraserinstitute.org/sites/default/files/waiting-your-turn-2023.pdf>
3. W3C. Web Content Accessibility Guidelines (WCAG) 2.2. <https://www.w3.org/TR/WCAG22/>

## License

MIT, copyright 2026 Ahron Ramos. See [LICENSE](LICENSE).
