# ClaimFlow — Project management case study

**Status:** Independent AI-assisted learning project. Fictional scenario and simulated planning artifacts. No employer, real customer, actual team assignment, production deployment, or measured business result is claimed.

## 1. Project charter

| Item | Scope |
|---|---|
| Problem | A hypothetical claims operations team needs consistent intake, ownership, status visibility and history. |
| Objective | Demonstrate a reproducible local claims workflow and the ability to translate business needs into testable requirements. |
| Deliverables | Local prototype, business requirements, acceptance criteria, a delivery backlog, test strategy, risk register, and release-readiness checklist. |
| Constraints | Synthetic data only; local execution; no real claims or third-party services. |
| Success criteria | A reviewer can reproduce the setup, complete the demo workflow, observe validated status transitions, and trace tests to requirements. |

## 2. Delivery plan

This is a proposed two-iteration learning plan, not a record of real sprint ceremonies or completed team work. Effort estimates are illustrative.

| Iteration | Scope | Review evidence |
|---|---|---|
| Baseline prototype | Intake, search, ownership, statuses, event history, dashboard; see existing code and requirements | Local demonstrations and unit tests |
| Iteration 1 | [Target dates and overdue filter](https://github.com/RiChi8500/claimflow/issues/1) (5 points); [UAT scenarios](https://github.com/RiChi8500/claimflow/issues/2) (3 points) | Working feature, test evidence, acceptance review |
| Iteration 2 | [Security/readiness gaps](https://github.com/RiChi8500/claimflow/issues/3) (3 points); [Aging and workload summary](https://github.com/RiChi8500/claimflow/issues/4) (5 points) | Reconciled metrics, risk review, no-go decision unless readiness criteria met |

Eight points per future iteration are a proposed planning assumption; no historical velocity has been measured.

## 3. Jira-ready workflow

Proposed statuses: Backlog → Selected → In Progress → Review → Done. Blocked work is flagged rather than counted as complete. Use epics for Workflow Improvement, Quality & Release Readiness, and Operational Reporting. Each linked GitHub issue is an open backlog item with user story, acceptance criteria, priority and planning estimate. This repository is not yet integrated with Jira.

## 4. Roles and communication

These are hypothetical roles for a simulated team; no real colleagues are represented.

| Role | Responsibility |
|---|---|
| Product owner | Prioritize outcomes and agree acceptance criteria |
| Project coordinator | Maintain backlog and dependencies, facilitate status reviews and risks |
| Developer | Implement and test changes; document decisions |
| QA reviewer | Execute independent acceptance tests and document evidence |
| Security reviewer | Assess privacy, access control and release readiness |

Cadence proposal: weekly backlog review, brief progress check as needed, end-of-iteration demo and retrospective. Log decisions, blockers and trade-offs. Do not invent meeting attendees or completion dates.

## 5. Risk and dependency register

| Risk | Likelihood / impact | Mitigation and release gate |
|---|---|---|
| Real data accidentally entered | Medium / high | Synthetic data only; no public exposure |
| Unvalidated target dates | Medium / medium | Server validation and boundary tests before feature acceptance |
| Misleading dashboard totals | Medium / medium | Reconcile aggregate counts to source records |
| Prototype mistaken for production | Medium / high | Transparent README; security review and explicit no-go |
| Scope expansion | Medium / medium | Prioritize backlog; defer authentication and production hosting until separate security evaluation |

## 6. Acceptance review and status

Use [business requirements](business-requirements.md) for baseline stories and [interview walkthrough](interview-walkthrough.md) for reproducible demo steps. For each future story, retain requirement link, test steps, expected result, actual result, pass/fail, date, and evidence. Open issues are not completed deliverables.

**Definition of done:** acceptance criteria met; code reviewed; automated tests pass; UAT evidence recorded; documentation updated; limitations understood.

**Production decision:** No-go at present. Authentication, authorization, privacy and retention controls, operational monitoring and backup/recovery are missing.

## 7. Interview preparation

Explain why requirements are testable, how priorities and estimates are different, what a dependency is, why an open issue is not delivery, and how the risk register informs a release decision. Review the repository and execute the walkthrough before representing any personal practical proficiency to a recruiter.
