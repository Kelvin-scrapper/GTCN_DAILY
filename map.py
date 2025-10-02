import pandas as pd
import os

# Hardcoded headers matching GTCN_DAILY_DATA.xlsx column order
GTCN_HEADERS = [
    'Unnamed: 0',
    'GTCN.TWN.SOVER.WLD.D',
    'GTCN.TWN.INDEPEND.WLD.D',
    'GTCN.TWN.WLD.D',
    'GTCN.TWN.WAR.WLD.D',
    'GTCN.CHN.WAR.WLD.D',
    'GTCN.CHN.MILITARY.WLD.D',
    'GTCN.TWN.MILITARY.WLD.D',
    'GTCN.TWN.INVASION.WLD.D',
    'GTCN.TWN.STRAITS.WLD.D',
    'GTCN.STRATAMB.WLD.D',
    'GTCN.STRATISL.WLD.D',
    'GTCN.CHN.TRADE.WLD.D',
    'GTCN.CHN.SANCTION.WLD.D',
    'GTCN.CHN.TARIF.WLD.D',
    'GTCN.CHN.TRADEWAR.WLD.D',
    'GTCN.CHN.BOYCOTT.WLD.D',
    'GTCN.CHN.HUMANRIGHT.WLD.D',
    'GTCN.CHN.ENTITYLIST.WLD.D'
]

# Hardcoded descriptive headers (first row)
DESCRIPTIVE_HEADERS = {
    'Unnamed: 0': None,
    'GTCN.TWN.SOVER.WLD.D': 'taiwan sovereignty',
    'GTCN.TWN.INDEPEND.WLD.D': 'taiwan independence',
    'GTCN.TWN.WLD.D': 'taiwan',
    'GTCN.TWN.WAR.WLD.D': 'taiwan war',
    'GTCN.CHN.WAR.WLD.D': 'China war',
    'GTCN.CHN.MILITARY.WLD.D': 'China military',
    'GTCN.TWN.MILITARY.WLD.D': 'Taiwan military',
    'GTCN.TWN.INVASION.WLD.D': 'taiwan invasion',
    'GTCN.TWN.STRAITS.WLD.D': 'Taiwan straits',
    'GTCN.STRATAMB.WLD.D': 'strategic ambiguity',
    'GTCN.STRATISL.WLD.D': 'Spratly Islands',
    'GTCN.CHN.TRADE.WLD.D': 'China trade',
    'GTCN.CHN.SANCTION.WLD.D': 'China sanctions',
    'GTCN.CHN.TARIF.WLD.D': 'China tariff',
    'GTCN.CHN.TRADEWAR.WLD.D': 'China trade war',
    'GTCN.CHN.BOYCOTT.WLD.D': 'China boycott',
    'GTCN.CHN.HUMANRIGHT.WLD.D': 'China human rights',
    'GTCN.CHN.ENTITYLIST.WLD.D': 'China entity list'
}

# Mapping from CSV files to GTCN headers
FILE_TO_HEADER_MAPPING = {
    'taiwan_sovereignty.csv': 'GTCN.TWN.SOVER.WLD.D',
    'taiwan_independence.csv': 'GTCN.TWN.INDEPEND.WLD.D',
    'taiwan.csv': 'GTCN.TWN.WLD.D',
    'taiwan_war.csv': 'GTCN.TWN.WAR.WLD.D',
    'china_war.csv': 'GTCN.CHN.WAR.WLD.D',
    'china_military.csv': 'GTCN.CHN.MILITARY.WLD.D',
    'taiwan_military.csv': 'GTCN.TWN.MILITARY.WLD.D',
    'taiwan_invasion.csv': 'GTCN.TWN.INVASION.WLD.D',
    'taiwan_straits.csv': 'GTCN.TWN.STRAITS.WLD.D',
    'strategic_ambiguity.csv': 'GTCN.STRATAMB.WLD.D',
    'spratly_islands.csv': 'GTCN.STRATISL.WLD.D',
    'china_trade.csv': 'GTCN.CHN.TRADE.WLD.D',
    'china_sanctions.csv': 'GTCN.CHN.SANCTION.WLD.D',
    'china_tariffs.csv': 'GTCN.CHN.TARIF.WLD.D',
    'china_trade_war.csv': 'GTCN.CHN.TRADEWAR.WLD.D',
    'china_boycott.csv': 'GTCN.CHN.BOYCOTT.WLD.D',
    'china_human_rights.csv': 'GTCN.CHN.HUMANRIGHT.WLD.D',
    'china_entity_list1.csv': 'GTCN.CHN.ENTITYLIST.WLD.D'
}

def read_and_map_data():
    """Read all CSV files from trends_data folder and map them to GTCN format"""

    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    trends_folder = os.path.join(script_dir, 'trends_data')

    if not os.path.exists(trends_folder):
        raise FileNotFoundError(f"trends_data folder not found at: {trends_folder}")

    # Initialize the result dataframe with None
    mapped_data = None

    # Read each CSV file and map to corresponding column
    for filename, header in FILE_TO_HEADER_MAPPING.items():
        file_path = os.path.join(trends_folder, filename)

        if not os.path.exists(file_path):
            print(f"Warning: {filename} not found, skipping...")
            continue

        # Read the CSV file
        df = pd.read_csv(file_path)

        # Assume first column is date and second column is the value
        df_temp = df.iloc[:, [0, 1]].copy()
        df_temp.columns = ['date', header]

        # Convert date to datetime for proper matching
        df_temp['date'] = pd.to_datetime(df_temp['date'])

        # Merge with existing data or create new dataframe
        if mapped_data is None:
            mapped_data = df_temp
        else:
            mapped_data = pd.merge(mapped_data, df_temp, on='date', how='outer')

        print(f"Mapped {filename} -> {header}")

    # Sort by date
    mapped_data = mapped_data.sort_values('date').reset_index(drop=True)

    # Convert date to string format without timestamp
    mapped_data['date'] = mapped_data['date'].dt.strftime('%Y-%m-%d')

    # Rename date column to match GTCN format
    mapped_data.rename(columns={'date': 'Unnamed: 0'}, inplace=True)

    # Reorder columns to match GTCN_HEADERS
    final_columns = [col for col in GTCN_HEADERS if col in mapped_data.columns]
    mapped_data = mapped_data[final_columns]

    # Create descriptive header row
    descriptive_row = {col: DESCRIPTIVE_HEADERS.get(col, '') for col in mapped_data.columns}
    descriptive_df = pd.DataFrame([descriptive_row])

    # Concatenate descriptive headers with data
    result = pd.concat([descriptive_df, mapped_data], ignore_index=True)

    return result

if __name__ == "__main__":
    print("Reading and mapping trends data...")
    print("=" * 80)

    result = read_and_map_data()

    print("\n" + "=" * 80)
    print(f"Mapped data shape: {result.shape[0]} rows, {result.shape[1]} columns")
    print(f"\nColumns: {list(result.columns)}")
    print("\nFirst 10 rows:")
    print(result.head(10))
    print("\nLast 10 rows:")
    print(result.tail(10))

    # Save to Excel file in the same directory as the script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(script_dir, 'MAPPED_GTCN_DATA.xlsx')
    result.to_excel(output_file, index=False)
    print(f"\nMapped data saved to: {output_file}")
