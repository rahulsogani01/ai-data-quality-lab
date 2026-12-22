import pandas as pd
from database_connections import get_sql_server_connection,get_duckdb_connection
from config_loader import load_config


def get_source_dataframe():
    config = load_config()
    source_table = config["source"]["table"]
    con = get_sql_server_connection()
    try:
            cursor = con.cursor()

            cursor.execute(f"""
                SELECT BOOKING_ID,
                       CUSTOMER_ID,
                       BOOKING_DATE,
                       REVENUE,
                       STATUS
                FROM {source_table}
            """)

            rows = cursor.fetchall()
            column_names = [column[0] for column in cursor.description]
    finally:
       con.close()
    df = pd.DataFrame(
         [tuple(row) for row in rows],
         columns=column_names
)
    return df


def get_target_dataframe():
     config = load_config()
     target_table = config["target"]["table"]
     con = get_duckdb_connection()
     try:
        query = f"""
            SELECT BOOKING_ID,
                   CUSTOMER_ID,
                   BOOKING_DATE,
                   REVENUE,
                   STATUS
            FROM {target_table}
        """
        result = con.execute(query)
        rows = result.fetchall()
        column_names = [column[0] for column in result.description]

        df = pd.DataFrame(
            rows,
            columns=column_names
        )
     finally:
            con.close()
     return df


def standardise_dataframe(df):
    df = df.copy()

    df["BOOKING_ID"] = df["BOOKING_ID"].astype("Int64")
    df["CUSTOMER_ID"] = df["CUSTOMER_ID"].astype("Int64")
    df["BOOKING_DATE"] = pd.to_datetime(df["BOOKING_DATE"]).astype("datetime64[us]")
    return df

def validate_primary_key(df, primary_key):

    duplicate_count = df[primary_key].duplicated().sum()
    null_count = df[primary_key].isna().sum()

    if duplicate_count > 0 or null_count > 0:
        print("Duplicate count:", duplicate_count)
        print("Null count:", null_count)
        return False
    else:
        return True

if __name__ == "__main__":

    # Step 1: Extract data
    source_df = get_source_dataframe()
    target_df = get_target_dataframe()

    # Step 2: Standardise data
    source_standardised = standardise_dataframe(source_df)
    target_standardised = standardise_dataframe(target_df)

    # Step 3: Primary key validation
    source_valid = validate_primary_key(source_standardised, "BOOKING_ID")
    target_valid = validate_primary_key(target_standardised, "BOOKING_ID")

    print("Source primary key valid:", source_valid)
    print("Target primary key valid:", target_valid)

        # Step 4: Merge source and target
    if source_valid and target_valid:
        merged_df = pd.merge(
            source_standardised,
            target_standardised,
            on="BOOKING_ID",
            how="outer",
            indicator=True,
            suffixes=("_source", "_target"),
            validate="one_to_one")
        #print (merged_df.head())
        #print (merged_df.shape)
        print (merged_df["_merge"].value_counts())
                # Step 5: Filter records
        # Write your three filtering statements here
        missing_records = merged_df[merged_df["_merge"] == "left_only"]
        additional_records = merged_df[merged_df["_merge"] == "right_only"]
        common_records = merged_df[merged_df["_merge"] == "both"]
        missing_booking =  missing_records["BOOKING_ID"]
        additional_booking = additional_records["BOOKING_ID"]
        #revenue_comparison=common_records["REVENUE_source"] == common_records["REVENUE_target"]
        source_revenue = common_records["REVENUE_source"]
        target_revenue = common_records["REVENUE_target"]
        values_equal = source_revenue.eq(target_revenue).fillna(False)
        both_null = source_revenue.isna() & target_revenue.isna()
        revenue_comparison = values_equal | both_null
        revenue_mismatches = common_records[revenue_comparison == False]
        revenue_discrepancies = revenue_mismatches[["BOOKING_ID", "REVENUE_source","REVENUE_target"]]


        print (revenue_discrepancies)
        print("Revenue Compare Outcome:",revenue_comparison.head())
        print("Revenue Compare Shape:",revenue_comparison.shape)
        revenue_counts = revenue_comparison.value_counts()

        matching_count = revenue_counts.get(True, 0)
        mismatching_count = revenue_counts.get(False, 0)

        print("Matched count:", matching_count)
        print("Mismatched count:", mismatching_count)
        # Print the three DataFrame shapes here
        print("Missing records:", missing_records.shape)
        print("Additional records:", additional_records.shape)
        print("Both records:", common_records.shape)
        print("Missing booking IDs:", missing_booking.tolist())
        print("Additional booking IDs:", additional_booking.tolist())

    else:
        print("Reconciliation blocked: Invalid primary key")