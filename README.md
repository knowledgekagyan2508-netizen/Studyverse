# STUDYVERSE (Android, Kotlin + Jetpack Compose + Supabase)

Study app for CBSE, UP Board and ICSE students of Class 10 and 12.

## Status of this delivery (Core MVP)

| Area | State |
|---|---|
| Board → Class → Stream → Subject → Chapter → Material, separate per board | Done (database + app) |
| Onboarding (name, board, class, stream for Class 12) and changing it later | Done |
| Study section: notes, revision notes, important / short / long questions, PDF + video links, sample / previous-year paper links | Done (UI + schema). Content is **sample**, see below |
| Online exam engine: chapter / subject / full mock tests, timer, palette, mark for review, next/previous, submit confirmation, auto-submit, results with explanations | Done |
| Student dashboard (welcome, board/class, subjects, daily goal, tests, average score, progress, recent activity, continue learning) | Done |
| Email + mobile-number (OTP) login, profile, saved progress | Done (needs Supabase, see below) |
| Points and daily streaks | Done (calculated on the server) |
| Weekly / monthly leaderboard, achievement badges | **Not yet**: points and streaks are already stored |
| Admin panel (web) | **Not yet**: database roles and write-policies for admins are already in place |
| Real previous-year papers as in-app tests | **Not yet**: the `pyq` test type works, but needs real papers from your content team |

## Run it in 2 minutes (demo mode, no server)

1. Install Android Studio, open this folder, let Gradle sync (it downloads the Gradle wrapper and libraries).
2. Run on a phone or emulator (Android 8.0+).
3. Leave `SUPABASE_URL` blank. The app runs on the bundled sample content; any email/password works and any 6-digit code works for mobile login. Data stays on the device.

## Run it with a real backend (Supabase)

1. Create a project at supabase.com.
2. SQL editor: run `supabase/schema.sql`, then `supabase/seed.sql`.
3. Authentication → Providers: Email is on by default (turn off "Confirm email" while testing, or users must click the email link before signing in). For mobile login, enable **Phone** and connect an SMS provider (Twilio, MessageBird, etc.). SMS costs are charged by that provider.
4. Copy `local.properties.example` to `local.properties`, set `SUPABASE_URL` and `SUPABASE_ANON_KEY` (Project settings → API; use the **anon/public** key, never the service-role key).
5. Rebuild and run.

To make someone an admin: `update profiles set role = 'admin' where email = 'you@example.com';`

## How it is built

- `app/.../data` – models, Supabase REST/auth client (OkHttp), `SupabaseRepository` (live) and `DemoRepository` (offline); chosen automatically in `StudyVerseApp`.
- `app/.../ui` – ViewModels (`AppViewModel`, `TestViewModel`), theme, components, screens, navigation.
- `supabase/schema.sql` – tables, row-level security, server functions.
- `tools/generate_content.py` – single source for sample content. Edit it and run `python3 tools/generate_content.py` to regenerate `content.json` and `seed.sql`.

### Security design
- The answer key (`questions.correct_index`) is **not readable by students**. Tests are fetched through `get_test_questions()` (no answers) and scored on the server by `submit_attempt()`, which also returns the explanations. Students cannot insert their own attempts or edit their points, streak or role (verified against a real PostgreSQL 16 database).
- Every student only sees their own profile, attempts and progress. Content tables are read-only for students.
- Tokens are kept in app-private storage; cloud backup is disabled; traffic is HTTPS only.

## Things you should know

- **This was not compiled.** The build environment had no Android SDK or internet, so the Kotlin code has been syntax-checked and reviewed by hand but never built. Expect to fix a few small compile errors on first sync; the logic and database were tested separately.
- **The syllabus content is sample content.** Subject and chapter lists follow the usual structure of each board (they differ between boards, e.g. ICSE Maths/Science), but have not been verified against the latest official syllabus. Only 12 chapters have written notes and 5 MCQs each (155 MCQs total); other chapters show clearly marked placeholder notes. Your subject experts must review and extend this. Video links are YouTube searches, and PDF / paper links point to official board websites.
- Mobile OTP login needs an SMS provider and will not work until one is configured.
