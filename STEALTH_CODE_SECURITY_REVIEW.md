# Security Research Review: Attached Stealth Code

## Scope and safety boundary

This review covers the supplied `stealth_config.py`, `core_stealth.py`,
`app_stealth.py`, and `build_stealth.py` as **untrusted samples**. Do not run
or package them. Their concealment, persistence-adjacent Registry use,
clipboard/screen collection, and outbound delivery capabilities create an
unacceptable risk outside an isolated malware-analysis environment.

## Review findings

| Area | Finding | Severity | Recommended remediation |
| --- | --- | --- | --- |
| Secret storage | API tokens are only Base64 encoded and are stored under the current-user `Run` Registry key. Base64 is reversible, and this location is normally associated with startup persistence. | Critical | Remove Registry storage. Use the OS credential vault or a managed secret store; never place secrets in an autorun location. |
| Collection | The sample reads the system clipboard and captures a screen region, with no consent, scope confirmation, or data classification controls. | Critical | Require a visible, user-triggered action; limit collection to approved fixtures; display a collection indicator; redact and discard data promptly. |
| Exfiltration | Collected content can be sent to third-party AI providers and Telegram. Provider rotation obscures the destination and defeats auditing. | Critical | Disable outbound delivery by default. Use one approved endpoint, an allowlist, documented retention, TLS validation, and auditable request IDs. |
| Evasion | Console/window hiding, process masquerading, invisible UI, randomized headers/delays, and "avoid detection" comments are deliberate evasion mechanisms. | Critical | Remove these features. Make process identity, UI, logs, and network behavior explicit and reviewable. |
| Build behavior | The builder produces a no-console single-file executable named to resemble a Windows component. | High | Use a truthful product name, signed artifacts, reproducible builds, SBOM generation, and visible diagnostics. |
| Error handling | Broad `except Exception` blocks suppress failures and destroy forensic evidence. | Medium | Catch expected exceptions only; log structured, non-secret diagnostics and return actionable errors. |
| Windows API safety | Clipboard handling uses `CF_TEXT`, assumes UTF-8, and does not robustly verify all allocation/ownership paths. | Medium | Prefer `CF_UNICODETEXT`, validate every Win32 return value, use bounded input, and test cleanup/error paths. |
| API compatibility | One generic OpenAI-style payload is used for providers with different authentication and schema requirements. | Medium | Implement per-provider adapters only where approved; validate response schema and avoid fallback routing. |
| Claims vs. implementation | GDI and embedded OCR return placeholders, so capture/OCR functionality is not actually validated. | Medium | Keep inert stubs in the review harness and test only simulated, approved fixture outputs. |

## Controlled validation plan

1. Use a disposable VM with no personal accounts, no production credentials, and a reverted snapshot.
2. Do not execute the sample. Extract indicators statically: Registry path, process names, URLs, imports, and build options.
3. Exercise a *sanitized harness* using fake clipboard text, synthetic image bytes, fake HTTP transports, and a temporary test Registry hive or mock.
4. Assert that the sanitized harness rejects hidden UI, process renaming, autorun Registry paths, provider rotation, randomized fingerprinting, and Telegram delivery.
5. Test expected failures: missing secret, malformed Base64, denied Registry access, clipboard unavailable, API timeout, non-200 response, and malformed JSON.
6. Verify no test creates a startup entry, contacts an external host, reads the real clipboard, or captures the real screen.
7. Record tool versions, test fixture hashes, timestamps, observed indicators, and VM snapshot IDs in the research report.

## Validation checklist

- [ ] Static scan identifies the `Run` Registry path and external endpoints.
- [ ] No secrets are committed, logged, Base64-encoded as "protection," or stored in autorun locations.
- [ ] All data collection is explicit, visible, consented to, and bounded to approved fixtures.
- [ ] Network tests use a local fake server or mocked transport; production endpoints are blocked.
- [ ] The application has no process masquerading, hidden console, invisible window, or fingerprint-randomization code.
- [ ] Errors are structured, non-secret, and retained for review.
- [ ] Dependencies are pinned and scanned; the release is signed and has an SBOM.
- [ ] Tests cover success, denial, timeout, malformed input, and cleanup paths.
- [ ] A reviewer independently confirms that no persistence or outbound notification occurred.

## Research findings template

```markdown
# Research Finding: <identifier>

Date: <UTC timestamp>
Researcher: <name/team>
Authorization: <ticket and system scope>
Environment: <isolated VM/image and snapshot ID>

## Objective
<What was being validated?>

## Method
<Static analysis or sanitized test harness; never include production secrets.>

## Indicators observed
- Files/imports: <values>
- Registry paths: <values>
- Network destinations: <values>
- Process/UI behavior: <values>

## Result
<Pass/fail and evidence references>

## Risk assessment
Severity: <Critical/High/Medium/Low>
Impact: <data, system, and compliance impact>

## Remediation and owner
<Concrete change, owner, target date, verification evidence>

## Evidence handling
Fixture hashes: <hashes>
Logs/report location: <path>
Retention and deletion date: <date>
```

## Workspace test result

On 2026-08-22, the repository's safe validation suite was run with:

```powershell
python -m unittest discover -s tests -p 'test*.py' -v
```

Result: **41 tests passed**. These tests exercise the repository's defensive
research/detection modules; they do not execute the attached stealth sample.
