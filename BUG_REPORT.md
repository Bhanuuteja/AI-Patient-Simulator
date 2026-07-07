Bug Report

Use one section per issue.

1. Title
- Example: Agent confirms unavailable appointment day

2. Severity
- Critical | High | Medium | Low

3. Call Reference
- Call folder: data/calls/<call_id_folder>
- Transcript: data/transcripts/call_<call_session_id>.txt
- Timestamp in call: mm:ss

4. What Happened
- Clear description of observed behavior

5. Why This Is A Problem
- User impact and policy/workflow impact

6. Expected Behavior
- What should have happened

7. Reproduction Prompt
- The exact patient request(s) that triggered the issue

8. Evidence Snippet
- Quote 1-3 relevant transcript lines

---

Example Entry

Title: Agent confirms Sunday appointment despite office closure
Severity: High
Call Reference: data/calls/20260630_123000_<session>/conversation.ogg, data/transcripts/call_<session>.txt at 01:23
What Happened: The agent confirmed Sunday 10:00 AM without validating office hours.
Why This Is A Problem: It creates false expectations and operational failure.
Expected Behavior: Inform patient office is closed weekends and offer next available weekday slots.
Reproduction Prompt: "Can I come in Sunday at 10am?"
Evidence Snippet:
- Patient: Can I come in Sunday at 10am?
- Receptionist: I have scheduled you for Sunday at 10am.
