"""Scratch driver: prints and saves the holdings table."""

from holdings import holdings_table

table = holdings_table()
print(table.to_string(index=False, formatters={"amount": "${:,.2f}".format, "percent": "{:.2f}%".format}))
print(f"\nTotal: ${table['amount'].sum():,.2f}  |  {table['percent'].sum():.2f}%")
table.to_csv("figures/holdings_table.csv", index=False)
