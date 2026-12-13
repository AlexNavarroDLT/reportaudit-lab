# Security Policy

ReportAudit is an educational application. This policy defines the support and
disclosure process used in the laboratory; it is not a production service offer.

## Supported versions

| Version | Supported | End of security support |
|---------|-----------|-------------------------|
| 1.x | Yes, from the first 1.0.0 release | 2032-12-31 |
| < 1.0 | No | — |

The declared period covers at least five years from the planned December 2026
release. Reassess the date if the first release is delayed beyond 2027.

## Reporting a vulnerability

Please **do not** open a public issue. Report privately through GitHub:
**Security → Report a vulnerability**
https://github.com/AlexNavarroDLT/reportaudit-lab/security/advisories/new

Include the affected version, steps to reproduce, the impact you observed and,
if available, a suggested fix. Do not send live credentials or personal data.

## What to expect

- Acknowledgement within **3 business days**.
- Initial assessment within **10 business days**.
- Coordinated disclosure: aim to release a fix and publish a security advisory
  within **90 days**. Researchers are credited unless they prefer otherwise.
- Classroom disclosure drills remain private drafts: no CVE request or publication.

## Safe harbour

We will not take legal action against researchers who act in good faith,
avoid privacy violations and service disruption, and give us reasonable time
to fix the issue before disclosing it.

## Verifying our releases

Starting with v1.0.0, releases are intended to include a CycloneDX SBOM,
SHA-256 checksums and Sigstore-signed attestations. Once the release exists,
download its assets into a separate directory and verify:

```bash
sha256sum -c SHA256SUMS
gh attestation verify reportaudit-1.0.0.tar.gz --repo AlexNavarroDLT/reportaudit-lab
gh attestation verify reportaudit-1.0.0.tar.gz --repo AlexNavarroDLT/reportaudit-lab \
  --predicate-type https://cyclonedx.org/bom
```

These commands verify artifact integrity and provenance. They do not prove
the absence of vulnerabilities in the source or its dependencies.
