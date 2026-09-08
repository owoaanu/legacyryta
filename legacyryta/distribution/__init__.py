"""legacyryta.distribution
~~~~~~~~~~~~~~~~~~~~~~~~
Automated commercial POD preflight auditing and packaging for Amazon KDP,
IngramSpark, and Lulu.
"""

from legacyryta.distribution.kdp_packager import (
    audit_submission_readiness,
    build_submission_report_html,
    build_distribution_package,
)

__all__ = [
    "audit_submission_readiness",
    "build_submission_report_html",
    "build_distribution_package",
]
