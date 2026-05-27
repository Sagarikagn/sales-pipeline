import os
import logging
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO,format='%(asctime)s - %(levelname)s - %(message)s')

INPUT_FILE = os.getenv("INPUT_FILE","data/raw_sales.csv")
OUTPUT_DIR=os.getenv("OUTPUT_DIR","output")

def extract(filepath: str) -> pd.DataFrame:
    try:
        df=pd.read_csv(filepath,encoding='utf-8')
        logging.info(f"Extracted {len(df)} rows from {filepath}")
        return df
    except FileNotFoundError:
        logging.error(f"Input file not found: {filepath}")
        raise

def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    valid_rows   = []
    invalid_rows = []

    for _, row in df.iterrows():
        try:
            # reject NaN explicitly before trying conversion
            if pd.isna(row["quantity"]) or pd.isna(row["unit_price"]):
                raise ValueError("missing required field")

            float(row["quantity"])
            float(row["unit_price"])
            valid_rows.append(row)

        except (ValueError, TypeError):
            logging.warning(
                f"Invalid row order_id={row['order_id']} — bad or missing quantity/price"
            )
            invalid_rows.append(row)

    valid_df   = pd.DataFrame(valid_rows).reset_index(drop=True)
    invalid_df = pd.DataFrame(invalid_rows).reset_index(drop=True)

    logging.info(f"Validation: {len(valid_df)} valid, {len(invalid_df)} invalid rows")
    return valid_df, invalid_df

def transform(df: pd.DataFrame) -> pd.DataFrame:
    df["quantity"]=df["quantity"].astype(float).astype(int)
    df["unit_price"]=df["unit_price"].astype(float)
    df["product"]=df["product"].str.strip().str.title()
    df["category"]=df["category"].str.strip().str.lower()
    df["region"]=df["region"].str.strip().str.lower()
    df["region"]=df["region"].fillna("unknown")
    df["revenue"]=df["quantity"]*df["unit_price"]
    df["price_tier"]=df["unit_price"].apply(lambda x: "premium" if x>30000 else "standard")
    df.columns=[ col.strip().lower().replace(" ","_")for col in df.columns]
    logging.info(f"Transform complete — {len(df)} rows, columns: {list(df.columns)}")
    return df

def analyse(df: pd.DataFrame) -> pd.DataFrame:
    summary=df.groupby(['category','region']).agg(
        total_revenue=("revenue","sum"),
        avg_price=("unit_price","mean"),
        orders_count=("order_id","count")
    ).reset_index()
    summary["avg_price"] = summary["avg_price"].round(2)
    logging.info(f"Analysis complete — {len(summary)} summary rows")
    return summary

def export(clean_df: pd.DataFrame,summary_df: pd.DataFrame,invalid_df: pd.DataFrame,output_dir: str)->None:
    os.makedirs(output_dir, exist_ok=True)
    clean_path=os.path.join(output_dir,"clean_sales.csv")
    summary_path=os.path.join(output_dir,"sales_summary.csv")
    invalid_path=os.path.join(output_dir,"invalid_sales.csv")

    clean_df.to_csv(clean_path,index=False,encoding='utf-8')
    logging.info(f"Saved clean data → {clean_path}")

    summary_df.to_json(summary_path,orient='records',indent=2)
    logging.info(f"Saved summary data → {summary_path}")
    
    if not invalid_df.empty:
        invalid_df.to_csv(invalid_path,index=False,encoding='utf-8')
        logging.warning(f"Saved {len(invalid_df)} invalid rows → {invalid_path}")


if __name__ == "__main__":
    logging.info("Pipeline started")
    raw_df=extract(INPUT_FILE)
    valid_df,invalid_df=validate(raw_df)
    clean_df=transform(valid_df)
    summary_df=analyse(clean_df)
    export(clean_df,summary_df,invalid_df,OUTPUT_DIR)
    logging.info("Pipeline completed successfully")
