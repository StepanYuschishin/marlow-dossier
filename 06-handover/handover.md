# Handover pack

> Module 6 · Write a Handover Pack the Owner Can Run
> Client Marlow Commercial Banking

## Who takes over

Technical owner: Sam Okonkwo

Domain champion: Priya Shah

Why these two: Sam Okonkwo is the named operational owner after handover. He coordinates the desk and escalates integration failures to Marlow IT. Priya Shah is the domain champion because she uses the drafts, understands the credit workflow and remains accountable for what goes to committee. A named technical engineer and documented technical escalation ownership are still missing.

## Final pack, after testing

# Marlow Handover Pack

**Technical owner:** Sam Okonkwo  
**Domain champion:** Priya Shah  
**Runbook:** Screen Feed Timeout

## Part 1. Who does what

**Sam Okonkwo:** Owns desk operations after handover, coordinates incidents and escalations. Books a facility only after the committee minute exists.

**Priya Shah:** Supports users of the credit-drafting workflow, reviews drafts, writes recommendations and signs committee submissions.

**Elena Voss:** Reviews compliance issues and clears or escalates screening cases through Northline.

**Marlow IT:** Investigates and repairs technical connections between Marlow and external systems.

**Dana Ruiz:** Business sponsor. Measures median cycle time and the four agreed compliance-return reasons.

**Handover acceptance:** Documentation must fit within four pages, and two analysts must independently process a file without the prototype's creator.

## Part 2. Runbook: Screen Feed Timeout

**Symptom:** Multiple drafts display `review, case: none` without a genuine Northline screening response.

**How to confirm:** Check the affected drafts, run history and execution trace. The documented incident showed Screen calls timing out after 30 seconds.

**Known cause:** Northline migrated its API from v2 to v3 while the pilot continued calling v2. Other potential causes are not established in the source files.

**Steps:**

1. Hold affected drafts. Tell Priya not to submit them with unverified screening data.
2. Check the execution trace and identify the first failed Screen call and affected files.
3. Ask Elena to verify authoritative screening statuses in Northline.
4. Escalate the connection problem to Marlow IT for endpoint and version verification.
5. After IT restores connectivity, run one isolated canary case and confirm an actual Screen response.
6. Regenerate every affected draft using fresh screening data.
7. Ask Priya to verify the updated queue and remaining policy blockers before use.

**When to stop and call:** If Screen data cannot be verified or an affected draft would be submitted, stop using that draft. Notify Priya, Elena and Marlow IT. Sam coordinates the operational response.

**Who takes it next:** Marlow IT handles the integration, Elena handles screening verification, Priya handles affected credit files, and Sam coordinates the desk.

**Tell users:** The screening connection failed, affected drafts are unreliable, manual processing remains necessary until verification, and updated drafts require review.

**Missing operational details:** Named IT engineer, tested shutdown procedure, exact monitoring configuration, API change-notification process and approved incident escalation deadlines.

## What I kept, and why

Kept: Screen Feed Timeout

Why: This failure affected six files simultaneously because a critical external API changed versions. The system continued drafting without verified screening data. It requires a coordinated technical and operational response and could recur across multiple clients.

## How it held up

My calls on the three notifications:

1. Wrong legal entity in a Vault file: Fix today

2. Median cycle time 7 days over 15 files: Log it

3. Elena asks why a file was marked ready: Stop

Where Sam Okonkwo made a different call from mine, or could not: The pack lacks detailed procedures for wrong-entity filings, false readiness and KPI breaches.

What I changed in the pack: Added escalation procedures, independent analyst acceptance criteria and explicit operational gaps.

Would they take on the desk with the pack: Not yet