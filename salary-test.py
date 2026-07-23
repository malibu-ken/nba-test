import pandas as pd

df = pd.read_csv('salary.csv')

# Top 2024-25 salaries
top_salaries = df.nlargest(30, '2024-25')[['Player', 'Team', '2024-25']]
top_salaries['2024-25'] = top_salaries['2024-25'].apply(lambda x: f"${x:,.0f}")

print("Highest Paid Players 2024-25:")
print(top_salaries)