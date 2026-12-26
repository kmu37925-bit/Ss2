# Security and release policy

- Public repository: no passwords, access tokens, production data, real database URLs or signing secrets. Store authorized secrets outside git; rotate leaked credentials.
- Use narrowly scoped permissions and disposable test services. Validate dependencies, lockfiles and scripts before installation; use only approved network destinations. Do not disable sandbox or checks.
- App readiness requires auth/authorization and tenant checks where applicable, input validation, safe output, secure sessions, dependency review, test evidence, privacy review and rollback plan. Security reviews are scoped evidence, not guarantees.
- Report vulnerabilities privately to owner, with minimal redacted evidence. Do not include exploitable details or secrets in public issues.
- Review branches only until explicit owner approval to merge/deploy. Do not enable hosting or integrations automatically. Repository protection must be configured independently, not assumed from prompts.
