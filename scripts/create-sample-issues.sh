#!/usr/bin/env bash
# Creates the four workshop issues in your own copy of this repository.
# Run from the repository root, after `gh auth login`.
set -euo pipefail

gh issue create --title "Delete an expense" --body "People sometimes add an expense by mistake. Add a Delete button on each row of the expenses table, and a DELETE /api/expenses/<id> endpoint behind it. Ask for confirmation before deleting. The totals must update after a delete."

gh issue create --title "Show the total per person" --body "Under the total per category, add a table with the total per person, highest first. Amounts in euro, formatted like the rest of the page."

gh issue create --title "Export expenses as CSV" --body "Add a link on the page that downloads all expenses as expenses.csv, with the columns date, person, category, amount, note. Amounts in euro with two decimals."

gh issue create --title "Turn this into a full accounting system" --body "We want invoicing, payroll, bank sync, VAT returns and multi-currency support, with a login for every employee."

echo "Done. Add the label 'factory' to the issues you want the factory to build."
