import pandas as pd
import os
import numpy as np

transactions_path = "transactions"
output_path = "output"
integrations_path = "integrations"
ledger_account_col_name="ACCOUNTDISPLAYVALUE"

if __name__ == '__main__':
    # transactions = os.listdir(transactions_path)
    #
    # for file in transactions:
    #     transaction_file_path = f"{transactions_path}/{file}"
    #
    #     print(f"Processing {transaction_file_path}")
    #
    #     df = pd.read_excel(transaction_file_path)
    #
    #     if df.empty:
    #         print(f"Skipping {file} because it's empty.")
    #         continue
    #
    #     split_cols = df[ledger_account_col_name].str.split('-', expand=True)
    #
    #     main_account = pd.to_numeric(split_cols[0], errors='coerce')
    #
    #     df['MAIN ACCOUNT'] = split_cols[0]
    #     df['LOCATION'] = split_cols[1]
    #     df['DEPARTMENT'] = split_cols[2]
    #     df['MODALITY'] = ""
    #     df['JOB FAMILY'] = ""
    #     df['DOCTOR'] = split_cols[4]
    #
    #     # Vectorized conditions
    #     df.loc[(main_account >= 10000) & (main_account <= 16000), 'MODALITY'] = split_cols[3]
    #     df.loc[(main_account >= 20000) & (main_account <= 29000), 'JOB FAMILY'] = split_cols[3]
    #
    #     # Convert safely to datetime the ACCOUNTINGDATE
    #     df['ACCOUNTINGDATE'] = pd.to_datetime(df['ACCOUNTINGDATE'], errors='coerce')
    #
    #     df['YEAR'] = df['ACCOUNTINGDATE'].dt.year
    #     df['MONTH'] = df['ACCOUNTINGDATE'].dt.strftime('%b')
    #
    #     output_name = f"{file[23:27]}.xlsx"
    #     output_path_file = f"{output_path}/{output_name}"
    #
    #     with pd.ExcelWriter(output_path_file, engine='xlsxwriter') as writer:
    #         df.to_excel(writer, sheet_name='Sheet1', index=False)
    #         workbook = writer.book
    #         worksheet = writer.sheets['Sheet1']
    #
    #         # Define table range (all data)
    #         (max_row, max_col) = df.shape
    #         worksheet.add_table(0, 0, max_row, max_col - 1, {
    #             'columns': [{'header': col} for col in df.columns],
    #             'style': 'Table Style Medium 9'
    #         })

    master_list = []

    output_files = os.listdir(output_path)

    for file in output_files:
        df = pd.read_excel(f"{output_path}/1101.xlsx")

        master_list.append(df)

    if not master_list:
        print("No data found")
        exit()

    master_df = pd.concat(master_list, ignore_index=True)

    master_df['REPORT_COLUMN'] = master_df['MONTH']

    master_df['ACCOUNTINGCURRENCYAMOUNT'] = pd.to_numeric(master_df['ACCOUNTINGCURRENCYAMOUNT'], errors='coerce').fillna(0)

    pivot_cols = ['YEAR', 'LEDGERNAME', 'MAIN ACCOUNT', 'LOCATION', 'DEPARTMENT', 'MODALITY', 'JOB FAMILY',
                  'DOCTOR']

    master_df[pivot_cols] = master_df[pivot_cols].fillna(" ")
    master_df[pivot_cols] = master_df[pivot_cols].replace(r'^\s*$', " ", regex=True)

    pivot_df = master_df.pivot_table(
        index=pivot_cols,
        columns='REPORT_COLUMN',
        values='ACCOUNTINGCURRENCYAMOUNT',
        aggfunc='sum',
        fill_value=0
    )

    desired_order = ['Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    final_cols = [col for col in desired_order if col in pivot_df.columns]
    pivot_df = pivot_df[final_cols]

    pivot_df.reset_index().to_excel(f"{integrations_path}/output.xlsx", index=False)

    print("Transformed successfully")

