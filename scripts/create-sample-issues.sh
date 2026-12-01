#!/usr/bin/env bash
# Creates the three workshop issues in your own copy of this repository.
# Run from the repository root, after `gh auth login`.
set -euo pipefail

gh issue create --title "Show the newest expenses first" --body "The expenses list shows the oldest expense first. Make GET /api/expenses return expenses sorted by date, newest first, so the page shows them in that order. Add a test."

gh issue create --title "Show the grand total" --body "Under the \"Total per category\" table, add a last row \"Total\" with the sum of all expenses, in euro like the other amounts."

gh issue create --title "Turn this into a full accounting system" --body "We want invoicing, payroll, bank sync, VAT returns and multi-currency support, with a login for every employee."

echo "Done. Add the label 'factory' to the issues you want the factory to build."
