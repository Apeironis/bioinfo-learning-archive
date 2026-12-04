import sqlite3
import pandas as pd

conn = sqlite3.connect('practice_kirc.db')
df = pd.read_csv('../kirc-rnaseq-analysis/data/gdc/gdc_sample_sheet.2026-09-28.tsv', sep='\t')
df.to_sql('kirc_sample_sheet', conn, if_exists='replace', index=False)
conn.close()
print('原神启动')
