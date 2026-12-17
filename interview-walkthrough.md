# Interview walkthrough

Before listing this project on your public profile, run it, review the code and complete the following practical walkthrough yourself. The initial implementation was generated with AI assistance; describe your own contributions accurately.

## Five-minute demo
1. Open the dashboard and explain the difference between total claims, action required, high-priority open claims and closed claims.
2. Submit a fictional claim with high priority; confirm the new ID and updated metrics.
3. Filter the queue and find that claim.
4. Change Submitted to Under review, assign a reviewer and add a note.
5. Show the activity log and explain why a direct transition from Submitted to Closed is disallowed.

## Questions to practice
- Why does the server validate workflow transitions even if the UI limits options? The API can be called directly, so the business rule belongs on the server.
- What is the difference between a functional requirement and acceptance criteria? A requirement describes a capability; acceptance criteria describe verifiable completion conditions.
- Why SQLite? It is easy to reproduce locally without an external database; a multi-user production deployment needs a different operational/security assessment.
- How is history recorded? Changes and notes create timestamped records associated with the claim. This is activity history, not a production-grade audit system.
- What is tested? Creation, persistence, valid and invalid transitions, required category, not-found behavior, and HTTP round trip.
- What is missing for production? Authentication, authorization, secure hosting, PII handling policies, audit integrity, backups and monitoring.

## Your next independent contribution
Add an optional target due date, an overdue filter, and a unit test for the date validation. Document your design decision and record a genuine commit. Do not list skills you cannot yet explain.
