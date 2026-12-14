# Contributing

Thanks for helping improve Master Stock Research Skill. Contributions should make company research more traceable, portable, or easier to verify.

## Before opening an issue

- Search existing issues to avoid duplicates.
- Include the file, workflow mode, market, and a minimal reproducible example where relevant.
- Do not post personal account details, private documents, or confidential investor information.
- For a security or privacy concern, do not publish sensitive details in a public issue; contact the maintainer privately through [GitHub](https://github.com/narayanwithme-gif).

## Pull request guidance

1. Open a focused issue first for larger changes; small documentation fixes can go directly to a pull request.
2. Explain the user problem and the evidence behind any market-specific claim.
3. Prefer regulator filings, audited reports, and exchange disclosures. Label secondary sources and dates.
4. Keep the skill research-only. Do not add broker connections, order execution, trade alerts, or unsupported investment claims.
5. Add or update synthetic fixtures and schemas when changing input behavior. Never commit investor or account data.
6. Update relevant setup, source, methodology, and worked-example documentation.
7. Run checks from the repository root:

   ```powershell
   python -m pip install -r requirements-dev.txt
   python -m unittest discover -s tests -v
   python scripts/validate_package.py
   ```

8. In the pull request, summarize the change, checks run, source links, and any platform/provider behavior that remains untested.

Submissions are reviewed for evidence quality, reproducibility, portability, and scope. Maintainers may request revisions before merging.
