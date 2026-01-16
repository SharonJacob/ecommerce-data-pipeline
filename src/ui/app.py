"""Simple Streamlit UI for the e-commerce data pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import polars as pl
import streamlit as st

# Add src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from cleaning.data_cleaner import DataCleaner
from data_generation.synthetic_data import EcommerceDataGenerator
from transformations.analytics import DataTransformer

DEFAULT_RAW_PATH = Path("data/raw/generated_messy_data.csv")
DEFAULT_CLEANED_PATH = Path("data/processed/cleaned_data.parquet")
DEFAULT_OUTPUT_DIR = Path("data/output")


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def save_uploaded_file(uploaded_file, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / uploaded_file.name
    file_path.write_bytes(uploaded_file.getbuffer())
    return file_path


def load_data(file_path: Path) -> pl.DataFrame:
    if file_path.suffix.lower() == ".parquet":
        return pl.read_parquet(file_path)
    return pl.read_csv(file_path)


def main() -> None:
    st.set_page_config(page_title="E-Commerce Pipeline UI", page_icon="🛒")
    st.title("🛒 E-Commerce Data Pipeline UI")
    st.caption("Generate data, upload raw files, clean data, and run analytics.")

    # Initialize session state for tracking step status
    if "step_1_running" not in st.session_state:
        st.session_state["step_1_running"] = False
    if "step_2_running" not in st.session_state:
        st.session_state["step_2_running"] = False
    if "step_3_running" not in st.session_state:
        st.session_state["step_3_running"] = False
    if "step_4_running" not in st.session_state:
        st.session_state["step_4_running"] = False

    # Check if any step is currently running
    any_step_running = (
        st.session_state["step_1_running"]
        or st.session_state["step_2_running"]
        or st.session_state["step_3_running"]
        or st.session_state["step_4_running"]
    )

    st.sidebar.header("📌 Current Paths")
    raw_path = Path(st.session_state.get("raw_data_path", DEFAULT_RAW_PATH))
    cleaned_path = Path(st.session_state.get("cleaned_data_path", DEFAULT_CLEANED_PATH))
    analytics_output_dir = Path(
        st.session_state.get("analytics_output_dir", DEFAULT_OUTPUT_DIR)
    )

    st.sidebar.text(f"Raw data: {raw_path}")
    st.sidebar.text(f"Cleaned data: {cleaned_path}")
    st.sidebar.text(f"Analytics dir: {analytics_output_dir}")

    # Show status if any step is running
    if any_step_running:
        current_step = "Unknown"
        if st.session_state["step_1_running"]:
            current_step = "Step 1: Generating Raw Data"
        elif st.session_state["step_2_running"]:
            current_step = "Step 2: Uploading Data"
        elif st.session_state["step_3_running"]:
            current_step = "Step 3: Cleaning Data"
        elif st.session_state["step_4_running"]:
            current_step = "Step 4: Running Analytics"

        st.sidebar.warning(f"🔄 Currently running: {current_step}")

    st.divider()

    st.subheader("1️⃣ Generate Raw Data")

    # Gray out this step if other steps are running (but not this one)
    step_1_disabled = (
        st.session_state["step_2_running"]
        or st.session_state["step_3_running"]
        or st.session_state["step_4_running"]
    )

    if step_1_disabled:
        st.markdown("*This step is disabled while another step is running*")

    with st.form("generate_form"):
        generate_rows = st.number_input(
            "Number of rows",
            min_value=100,
            max_value=100_000_000,
            value=1000,
            step=1000,
            help="Can generate up to 100 million rows. Large datasets may take significant time to generate.",
            disabled=step_1_disabled,
        )
        generate_seed = st.number_input(
            "Random seed", min_value=1, value=42, step=1, disabled=step_1_disabled
        )
        output_path = st.text_input(
            "Output CSV path", value=str(DEFAULT_RAW_PATH), disabled=step_1_disabled
        )
        submitted = st.form_submit_button(
            "Generate raw data",
            disabled=step_1_disabled or st.session_state["step_1_running"],
        )

    if submitted and not step_1_disabled:
        # Set step 1 as running and store form values
        st.session_state["step_1_running"] = True
        st.session_state["generate_rows"] = generate_rows
        st.session_state["generate_seed"] = generate_seed
        st.session_state["output_path"] = output_path
        # Don't call st.rerun() here - process immediately

    # Handle the actual data generation if step 1 is running
    if st.session_state["step_1_running"]:
        # Create progress bar and status
        progress_bar = st.progress(0)
        status_text = st.empty()

        def update_progress(current: int, total: int, message: str):
            """Callback function to update progress in UI."""
            progress = min(current / total, 1.0) if total > 0 else 0.0
            progress_bar.progress(progress)
            status_text.text(
                f"{message} ({current:,} / {total:,} rows - {progress*100:.1f}%)"
            )

        try:
            generator = EcommerceDataGenerator(
                seed=int(st.session_state.get("generate_seed", 42))
            )
            data = generator.generate_messy_ecommerce_data(
                int(st.session_state.get("generate_rows", 1000)),
                progress_callback=update_progress,
            )
            output_file = Path(st.session_state.get("output_path", DEFAULT_RAW_PATH))
            ensure_parent_dir(output_file)

            status_text.text("Saving data to file...")
            data.write_csv(output_file)
            st.session_state["raw_data_path"] = str(output_file)

            progress_bar.progress(1.0)
            status_text.text(f"✅ Generated {data.height:,} rows → {output_file}")
            st.success(f"Generated {data.height:,} rows → {output_file}")

            # Reset step 1 running status
            st.session_state["step_1_running"] = False

        except Exception as e:
            status_text.error(f"Error generating data: {str(e)}")
            st.error(f"Error: {str(e)}")
            # Reset step 1 running status on error
            st.session_state["step_1_running"] = False

    st.divider()

    st.subheader("2️⃣ Upload Raw Data")

    # Gray out this step if other steps are running or if step 1 is running
    step_2_disabled = (
        st.session_state["step_1_running"]
        or st.session_state["step_3_running"]
        or st.session_state["step_4_running"]
    )

    if step_2_disabled:
        st.markdown("*This step is disabled while another step is running*")

    st.info(
        "💡 **Upload only if you're not using generated data above.** "
        "If you generated data in step 1, you can skip this step."
    )
    uploaded_file = st.file_uploader(
        "Upload a CSV or Parquet file (optional - only if not using generated data)",
        type=["csv", "parquet"],
        disabled=step_2_disabled,
    )
    upload_dir = st.text_input(
        "Upload directory", value="data/raw", disabled=step_2_disabled
    )

    upload_button_pressed = st.button(
        "Save uploaded file",
        disabled=step_2_disabled
        or not uploaded_file
        or st.session_state["step_2_running"],
    )

    if upload_button_pressed and uploaded_file and not step_2_disabled:
        st.session_state["step_2_running"] = True
        st.session_state["upload_file"] = uploaded_file
        st.session_state["upload_dir"] = upload_dir
        # Don't call st.rerun() here - process immediately

    # Handle the actual file upload if step 2 is running
    if st.session_state["step_2_running"]:
        with st.spinner("Saving uploaded file..."):
            try:
                file_path = save_uploaded_file(
                    st.session_state["upload_file"],
                    Path(st.session_state["upload_dir"]),
                )
                st.session_state["raw_data_path"] = str(file_path)
                st.success(f"Saved upload to {file_path}")

                # Reset step 2 running status
                st.session_state["step_2_running"] = False
                # Clean up temporary session state
                if "upload_file" in st.session_state:
                    del st.session_state["upload_file"]
                if "upload_dir" in st.session_state:
                    del st.session_state["upload_dir"]

            except Exception as e:
                st.error(f"Error saving file: {str(e)}")
                # Reset step 2 running status on error
                st.session_state["step_2_running"] = False

    st.divider()

    st.subheader("3️⃣ Clean Data")

    # Gray out this step if other steps are running or if step 1 or 2 is running
    step_3_disabled = (
        st.session_state["step_1_running"]
        or st.session_state["step_2_running"]
        or st.session_state["step_4_running"]
    )

    if step_3_disabled:
        st.markdown("*This step is disabled while another step is running*")

    st.write("Clean the selected raw dataset and store it as Parquet.")

    # Option to upload file for cleaning
    clean_uploaded_file = st.file_uploader(
        "Or upload a file to clean directly",
        type=["csv", "parquet"],
        key="clean_upload",
        disabled=step_3_disabled,
    )

    if clean_uploaded_file and not step_3_disabled:
        # Save uploaded file temporarily
        temp_upload_path = save_uploaded_file(
            clean_uploaded_file, Path("data/raw/temp")
        )
        st.info(f"📁 Uploaded file: {temp_upload_path}")
        clean_input = st.text_input(
            "Raw data path",
            value=str(temp_upload_path),
            help=f"Default: {DEFAULT_RAW_PATH}",
            disabled=step_3_disabled,
        )
    else:
        clean_input = st.text_input(
            "Raw data path",
            value=str(raw_path),
            help=f"Default: {DEFAULT_RAW_PATH}",
            disabled=step_3_disabled,
        )

    clean_output = st.text_input(
        "Cleaned output path",
        value=str(DEFAULT_CLEANED_PATH),
        help=f"Default: {DEFAULT_CLEANED_PATH}",
        disabled=step_3_disabled,
    )

    clean_button_pressed = st.button(
        "Run cleaning", disabled=step_3_disabled or st.session_state["step_3_running"]
    )

    if clean_button_pressed and not step_3_disabled:
        st.session_state["step_3_running"] = True
        st.session_state["clean_input"] = clean_input
        st.session_state["clean_output"] = clean_output
        # Don't call st.rerun() here - process immediately

    # Handle the actual cleaning if step 3 is running
    if st.session_state["step_3_running"]:
        input_path = Path(st.session_state.get("clean_input", clean_input))
        if not input_path.exists():
            st.error(f"Input file not found: {input_path}")
            st.session_state["step_3_running"] = False
        else:
            with st.spinner("Cleaning data..."):
                try:
                    raw_data = load_data(input_path)
                    cleaner = DataCleaner()
                    cleaned_data = cleaner.clean_all(raw_data)
                    output_file = Path(
                        st.session_state.get("clean_output", clean_output)
                    )
                    ensure_parent_dir(output_file)
                    cleaned_data.write_parquet(output_file, compression="snappy")
                    st.session_state["cleaned_data_path"] = str(output_file)

                    st.success(f"Cleaned {cleaned_data.height:,} rows → {output_file}")
                    st.json(cleaner.get_cleaning_stats())

                    # Reset step 3 running status
                    st.session_state["step_3_running"] = False
                    # Clean up temporary session state
                    if "clean_input" in st.session_state:
                        del st.session_state["clean_input"]
                    if "clean_output" in st.session_state:
                        del st.session_state["clean_output"]

                except Exception as e:
                    st.error(f"Error cleaning data: {str(e)}")
                    # Reset step 3 running status on error
                    st.session_state["step_3_running"] = False

    st.divider()

    st.subheader("4️⃣ Generate Analytics")

    # Gray out this step if other steps are running or if step 1, 2, or 3 is running
    step_4_disabled = (
        st.session_state["step_1_running"]
        or st.session_state["step_2_running"]
        or st.session_state["step_3_running"]
    )

    if step_4_disabled:
        st.markdown("*This step is disabled while another step is running*")

    analytics_input = st.text_input(
        "Cleaned data path",
        value=str(cleaned_path),
        help=f"Default: {DEFAULT_CLEANED_PATH} | For testing: data/processed/test_cleaned_data.parquet",
        disabled=step_4_disabled,
    )
    analytics_output = st.text_input(
        "Analytics output directory",
        value=str(DEFAULT_OUTPUT_DIR),
        help=f"Default: {DEFAULT_OUTPUT_DIR}",
        disabled=step_4_disabled,
    )

    analytics_button_pressed = st.button(
        "Run analytics", disabled=step_4_disabled or st.session_state["step_4_running"]
    )

    # Add a clear analytics button for testing
    if "analytics_data" in st.session_state:
        if st.button(
            "🗑️ Clear Analytics Data", help="Clear stored analytics for testing"
        ):
            del st.session_state["analytics_data"]
            st.rerun()

    if analytics_button_pressed and not step_4_disabled:
        st.session_state["step_4_running"] = True
        st.session_state["analytics_input"] = analytics_input
        st.session_state["analytics_output"] = analytics_output
        # Don't call st.rerun() here - process immediately

    # Handle the actual analytics if step 4 is running
    if st.session_state["step_4_running"]:
        input_path = Path(st.session_state.get("analytics_input", analytics_input))
        if not input_path.exists():
            st.error(f"Input file not found: {input_path}")
            st.session_state["step_4_running"] = False
        else:
            with st.spinner("Running analytics..."):
                try:
                    cleaned_data = load_data(input_path)
                    transformer = DataTransformer()
                    analytics = transformer.generate_all_analytics(cleaned_data)
                    output_dir = Path(
                        st.session_state.get("analytics_output", analytics_output)
                    )
                    output_dir.mkdir(parents=True, exist_ok=True)
                    transformer.save_analytics_to_files(analytics, str(output_dir))
                    transformer.close_connection()
                    st.session_state["analytics_output_dir"] = str(output_dir)
                    st.session_state["analytics_data"] = analytics

                    st.success(f"Analytics saved to {output_dir}")

                    # Reset step 4 running status
                    st.session_state["step_4_running"] = False
                    # Clean up temporary session state
                    if "analytics_input" in st.session_state:
                        del st.session_state["analytics_input"]
                    if "analytics_output" in st.session_state:
                        del st.session_state["analytics_output"]
                    # Don't call st.rerun() here - let the visualization code execute

                except Exception as e:
                    st.error(f"Error running analytics: {str(e)}")
                    # Reset step 4 running status on error
                    st.session_state["step_4_running"] = False

    # Display analytics visualizations if available
    if "analytics_data" in st.session_state:
        analytics = st.session_state["analytics_data"]
        st.divider()
        st.subheader("📊 Analytics Dashboard")

        # 1. Monthly Sales Summary
        if "monthly_sales_summary" in analytics:
            st.markdown("### 📅 Monthly Sales Summary")
            monthly_df = analytics["monthly_sales_summary"]

            if monthly_df.height > 0:
                # Convert to pandas for easier charting
                monthly_pd = monthly_df.to_pandas()

                # Use month_year if available, otherwise create date from year/month
                if "month_year" in monthly_pd.columns:
                    monthly_pd["date"] = pd.to_datetime(monthly_pd["month_year"])
                elif "year" in monthly_pd.columns and "month" in monthly_pd.columns:
                    monthly_pd["date"] = pd.to_datetime(
                        monthly_pd["year"].astype(str)
                        + "-"
                        + monthly_pd["month"].astype(str)
                        + "-01"
                    )

                if "date" in monthly_pd.columns:
                    monthly_pd = monthly_pd.sort_values("date")
                    date_col = "date"
                else:
                    date_col = (
                        "month_name"
                        if "month_name" in monthly_pd.columns
                        else monthly_pd.columns[0]
                    )

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### Monthly Summary Data")
                    st.dataframe(monthly_pd, use_container_width=True)
                with col2:
                    st.markdown("#### Revenue Trend")
                    if (
                        "total_revenue" in monthly_pd.columns
                        and date_col in monthly_pd.columns
                    ):
                        st.line_chart(
                            monthly_pd.set_index(date_col)[["total_revenue"]],
                            use_container_width=True,
                        )
                    else:
                        st.write(
                            f"Cannot create chart - missing columns. Available columns: {list(monthly_pd.columns)}"
                        )
            else:
                st.warning("Monthly sales summary is empty")

                # Additional charts
                col1, col2 = st.columns(2)
                with col1:
                    if (
                        "total_quantity" in monthly_pd.columns
                        and date_col in monthly_pd.columns
                    ):
                        st.bar_chart(
                            monthly_pd.set_index(date_col)[["total_quantity"]],
                            use_container_width=True,
                        )
                with col2:
                    if (
                        "avg_discount_percent" in monthly_pd.columns
                        and date_col in monthly_pd.columns
                    ):
                        st.bar_chart(
                            monthly_pd.set_index(date_col)[["avg_discount_percent"]],
                            use_container_width=True,
                        )

        # 2. Top Products
        if "top_products" in analytics:
            st.markdown("### 🏆 Top Products")
            top_products = analytics["top_products"]

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 💰 Top Products by Revenue")
                if (
                    "top_by_revenue" in top_products
                    and top_products["top_by_revenue"].height > 0
                ):
                    revenue_df = top_products["top_by_revenue"]
                    revenue_pd = revenue_df.to_pandas()
                    st.dataframe(revenue_pd, use_container_width=True)

                    # Chart
                    if "total_revenue" in revenue_pd.columns:
                        chart_data = revenue_pd.set_index("product_name")[
                            ["total_revenue"]
                        ]
                        st.bar_chart(chart_data, use_container_width=True)

            with col2:
                st.markdown("#### 📦 Top Products by Units Sold")
                if (
                    "top_by_units" in top_products
                    and top_products["top_by_units"].height > 0
                ):
                    units_df = top_products["top_by_units"]
                    units_pd = units_df.to_pandas()
                    st.dataframe(units_pd, use_container_width=True)

                    # Chart
                    if "total_units_sold" in units_pd.columns:
                        chart_data = units_pd.set_index("product_name")[
                            ["total_units_sold"]
                        ]
                        st.bar_chart(chart_data, use_container_width=True)

        # 3. Anomaly Records
        if "anomaly_records" in analytics:
            st.markdown("### ⚠️ Anomaly Records (High Revenue Transactions)")
            anomaly_df = analytics["anomaly_records"]
            if anomaly_df.height > 0:
                anomaly_pd = anomaly_df.to_pandas()
                st.dataframe(anomaly_pd, use_container_width=True)

                # Chart showing anomaly revenue vs normal
                if "revenue" in anomaly_pd.columns:
                    st.bar_chart(
                        anomaly_pd.set_index("order_id")[["revenue"]],
                        use_container_width=True,
                    )

        # 4. Category Analysis
        if "category_analysis" in analytics:
            st.markdown("### 📂 Category Analysis")
            category_df = analytics["category_analysis"]
            if category_df.height > 0:
                category_pd = category_df.to_pandas()

                col1, col2 = st.columns(2)
                with col1:
                    st.dataframe(category_pd, use_container_width=True)
                with col2:
                    if "total_revenue" in category_pd.columns:
                        chart_data = category_pd.set_index("category")[
                            ["total_revenue"]
                        ]
                        st.bar_chart(chart_data, use_container_width=True)

                # Additional category metrics
                if "total_units" in category_pd.columns:
                    st.bar_chart(
                        category_pd.set_index("category")[["total_units"]],
                        use_container_width=True,
                    )
                elif "total_quantity" in category_pd.columns:
                    st.bar_chart(
                        category_pd.set_index("category")[["total_quantity"]],
                        use_container_width=True,
                    )

        # 5. Regional Analysis
        if "regional_analysis" in analytics:
            st.markdown("### 🌍 Regional Analysis")
            regional_df = analytics["regional_analysis"]
            if regional_df.height > 0:
                regional_pd = regional_df.to_pandas()

                col1, col2 = st.columns(2)
                with col1:
                    st.dataframe(regional_pd, use_container_width=True)
                with col2:
                    if "total_revenue" in regional_pd.columns:
                        chart_data = regional_pd.set_index("region")[["total_revenue"]]
                        st.bar_chart(chart_data, use_container_width=True)

                # Additional regional metrics
                if "total_units" in regional_pd.columns:
                    st.bar_chart(
                        regional_pd.set_index("region")[["total_units"]],
                        use_container_width=True,
                    )
                elif "total_quantity" in regional_pd.columns:
                    st.bar_chart(
                        regional_pd.set_index("region")[["total_quantity"]],
                        use_container_width=True,
                    )

        # Summary statistics
        st.markdown("### 📈 Summary Statistics")
        summary_stats = {
            "Monthly Sales Summary": (
                analytics["monthly_sales_summary"].height
                if "monthly_sales_summary" in analytics
                else 0
            ),
            "Top Products (by Revenue)": (
                analytics["top_products"]["top_by_revenue"].height
                if "top_products" in analytics
                and "top_by_revenue" in analytics["top_products"]
                else 0
            ),
            "Top Products (by Units)": (
                analytics["top_products"]["top_by_units"].height
                if "top_products" in analytics
                and "top_by_units" in analytics["top_products"]
                else 0
            ),
            "Anomaly Records": (
                analytics["anomaly_records"].height
                if "anomaly_records" in analytics
                else 0
            ),
            "Category Analysis": (
                analytics["category_analysis"].height
                if "category_analysis" in analytics
                else 0
            ),
            "Regional Analysis": (
                analytics["regional_analysis"].height
                if "regional_analysis" in analytics
                else 0
            ),
        }
        st.json(summary_stats)


if __name__ == "__main__":
    main()
