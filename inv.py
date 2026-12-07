import os
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Inventory & Billing Management System",
    page_icon="📦",
    layout="wide",
)

DATA_DIR = "data"
PRODUCTS_FILE = os.path.join(DATA_DIR, "products.csv")
SALES_FILE = os.path.join(DATA_DIR, "sales.csv")
SALE_ITEMS_FILE = os.path.join(DATA_DIR, "sale_items.csv")

PRODUCT_COLS = [
    "product_id",
    "name",
    "category",
    "purchase_price",
    "selling_price",
    "stock_quantity",
]
SALES_COLS = [
    "bill_id",
    "bill_date",
    "customer_name",
    "customer_contact",
    "total_amount",
]
SALE_ITEM_COLS = [
    "bill_id",
    "product_id",
    "product_name",
    "quantity",
    "unit_price",
    "line_total",
]


def init_storage():
    """Ensure data directory and CSV files exist with proper headers."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(PRODUCTS_FILE):
        pd.DataFrame(columns=PRODUCT_COLS).to_csv(PRODUCTS_FILE, index=False)
    if not os.path.exists(SALES_FILE):
        pd.DataFrame(columns=SALES_COLS).to_csv(SALES_FILE, index=False)
    if not os.path.exists(SALE_ITEMS_FILE):
        pd.DataFrame(columns=SALE_ITEM_COLS).to_csv(SALE_ITEMS_FILE, index=False)


def load_products() -> pd.DataFrame:
    df = pd.read_csv(PRODUCTS_FILE, dtype={"product_id": str, "name": str, "category": str})
    if not df.empty:
        df["purchase_price"] = pd.to_numeric(df["purchase_price"], errors="coerce").fillna(0.0)
        df["selling_price"] = pd.to_numeric(df["selling_price"], errors="coerce").fillna(0.0)
        df["stock_quantity"] = pd.to_numeric(df["stock_quantity"], errors="coerce").fillna(0).astype(int)
    return df


def save_products(df: pd.DataFrame):
    df.to_csv(PRODUCTS_FILE, index=False)


def load_sales() -> pd.DataFrame:
    df = pd.read_csv(
        SALES_FILE,
        dtype={"bill_id": str, "bill_date": str, "customer_name": str, "customer_contact": str},
    )
    if not df.empty:
        df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0.0)
    return df


def save_sales(df: pd.DataFrame):
    df.to_csv(SALES_FILE, index=False)


def load_sale_items() -> pd.DataFrame:
    df = pd.read_csv(
        SALE_ITEMS_FILE,
        dtype={"bill_id": str, "product_id": str, "product_name": str},
    )
    if not df.empty:
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0.0)
        df["line_total"] = pd.to_numeric(df["line_total"], errors="coerce").fillna(0.0)
    return df


def save_sale_items(df: pd.DataFrame):
    df.to_csv(SALE_ITEMS_FILE, index=False)


def generate_bill_id(sales_df: pd.DataFrame) -> str:
    """Generate a unique sequential bill ID like BILL-1001."""
    if sales_df.empty:
        return "BILL-1001"
    existing_nums = []
    for b_id in sales_df["bill_id"].dropna():
        parts = str(b_id).split("-")
        if len(parts) == 2 and parts[1].isdigit():
            existing_nums.append(int(parts[1]))
    next_num = max(existing_nums, default=1000) + 1
    return f"BILL-{next_num}"


init_storage()

if "bill_cart" not in st.session_state:
    st.session_state.bill_cart = []
if "confirm_delete_id" not in st.session_state:
    st.session_state.confirm_delete_id = None


st.sidebar.title("📦 Shop Manager")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Products", "Stock Management", "Create Bill", "Sales History"],
)

st.title("Inventory & Billing Management System")

if page == "Dashboard":
    st.header("Dashboard Overview")

    products_df = load_products()
    sales_df = load_sales()
    sale_items_df = load_sale_items()

    total_products = len(products_df)
    total_stock_units = int(products_df["stock_quantity"].sum()) if not products_df.empty else 0
    total_bills = len(sales_df)
    total_sales_amount = float(sales_df["total_amount"].sum()) if not sales_df.empty else 0.0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", total_products)
    col2.metric("Total Units in Stock", total_stock_units)
    col3.metric("Total Bills / Sales Count", total_bills)
    col4.metric("Total Sales Amount", f"₹ {total_sales_amount:,.2f}")

    st.divider()


    if not products_df.empty:
        low_stock_df = products_df[products_df["stock_quantity"] <= 5]
        if not low_stock_df.empty:
            st.warning(f" {len(low_stock_df)} product(s) have low stock (5 or fewer units remaining).")
            st.dataframe(
                low_stock_df[["product_id", "name", "category", "stock_quantity"]],
                use_container_width=True,
                hide_index=True,
            )

    
    st.subheader("Category-Wise Sales Summary")
    if not sale_items_df.empty and not products_df.empty:
        merged = sale_items_df.merge(
            products_df[["product_id", "category"]],
            on="product_id",
            how="left",
        )
        merged["category"] = merged["category"].fillna("Uncategorized")
        cat_summary = (
            merged.groupby("category", as_index=False)
            .agg(
                Units_Sold=("quantity", "sum"),
                Total_Revenue=("line_total", "sum"),
            )
            .sort_values(by="Total_Revenue", ascending=False)
        )
        st.dataframe(cat_summary, use_container_width=True, hide_index=True)
    else:
        st.info("No sales recorded yet to display category-wise totals.")


elif page == "Products":
    st.header("Product Management")
    products_df = load_products()

    tab_add, tab_view, tab_edit = st.tabs(["➕ Add Product", "📋 View & Search Products", "✏️ Update / Delete Product"])

    # --- Add Product ---
    with tab_add:
        st.subheader("Add New Product")
        with st.form("add_product_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            prod_id = c1.text_input("Product ID *", placeholder="e.g., P101").strip()
            prod_name = c2.text_input("Product Name *", placeholder="e.g., Wireless Mouse").strip()

            c3, c4 = st.columns(2)
            category_choice = c3.selectbox(
                "Category *",
                ["Electronics", "Groceries", "Stationery", "Mobile Accessories", "Clothing", "Other"],
            )
            custom_cat = c4.text_input("Custom Category (if 'Other' selected)").strip()

            c5, c6, c7 = st.columns(3)
            purchase_price = c5.number_input("Purchase Price *", min_value=0.0, step=1.0, format="%.2f")
            selling_price = c6.number_input("Selling Price *", min_value=0.0, step=1.0, format="%.2f")
            opening_stock = c7.number_input("Opening Stock *", min_value=0, step=1, value=0)

            submitted = st.form_submit_button("Save Product")

            if submitted:
                final_category = custom_cat if category_choice == "Other" and custom_cat else category_choice
                existing_ids = products_df["product_id"].str.lower().tolist() if not products_df.empty else []

                
                if not prod_id or not prod_name:
                    st.error("Product ID and Product Name cannot be empty.")
                elif prod_id.lower() in existing_ids:
                    st.error(f"Product ID '{prod_id}' already exists. Product IDs must be unique.")
                elif purchase_price <= 0 or selling_price <= 0:
                    st.error("Purchase Price and Selling Price must be greater than zero.")
                elif opening_stock < 0:
                    st.error("Stock quantity cannot be negative.")
                else:
                    new_row = pd.DataFrame(
                        [
                            {
                                "product_id": prod_id,
                                "name": prod_name,
                                "category": final_category,
                                "purchase_price": float(purchase_price),
                                "selling_price": float(selling_price),
                                "stock_quantity": int(opening_stock),
                            }
                        ]
                    )
                    products_df = pd.concat([products_df, new_row], ignore_index=True)
                    save_products(products_df)
                    st.success(f"Product '{prod_name}' ({prod_id}) added successfully!")

    
    with tab_view:
        st.subheader("Product Catalog")
        if products_df.empty:
            st.info("No products found. Add products in the 'Add Product' tab.")
        else:
            search_query = st.text_input("Search by Product ID, Name, or Category").strip().lower()
            filtered_df = products_df
            if search_query:
                filtered_df = products_df[
                    products_df["product_id"].str.lower().str.contains(search_query, na=False)
                    | products_df["name"].str.lower().str.contains(search_query, na=False)
                    | products_df["category"].str.lower().str.contains(search_query, na=False)
                ]
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    
    with tab_edit:
        st.subheader("Update or Delete Existing Product")
        if products_df.empty:
            st.info("No products available to edit or delete.")
        else:
            product_options = {
                f"{row['product_id']} - {row['name']}": row["product_id"]
                for _, row in products_df.iterrows()
            }
            selected_label = st.selectbox("Select Product", list(product_options.keys()))
            selected_id = product_options[selected_label]
            prod_row = products_df[products_df["product_id"] == selected_id].iloc[0]

            with st.form("update_product_form"):
                u_name = st.text_input("Product Name *", value=prod_row["name"]).strip()
                u_cat = st.text_input("Category *", value=prod_row["category"]).strip()
                c1, c2 = st.columns(2)
                u_purchase = c1.number_input(
                    "Purchase Price *", min_value=0.0, value=float(prod_row["purchase_price"]), step=1.0, format="%.2f"
                )
                u_selling = c2.number_input(
                    "Selling Price *", min_value=0.0, value=float(prod_row["selling_price"]), step=1.0, format="%.2f"
                )
                update_btn = st.form_submit_button("Update Details")

                if update_btn:
                    if not u_name or not u_cat:
                        st.error("Product Name and Category cannot be empty.")
                    elif u_purchase <= 0 or u_selling <= 0:
                        st.error("Prices must be greater than zero.")
                    else:
                        idx = products_df.index[products_df["product_id"] == selected_id][0]
                        products_df.at[idx, "name"] = u_name
                        products_df.at[idx, "category"] = u_cat
                        products_df.at[idx, "purchase_price"] = float(u_purchase)
                        products_df.at[idx, "selling_price"] = float(u_selling)
                        save_products(products_df)
                        st.success(f"Updated '{u_name}' ({selected_id}) successfully!")
                        st.rerun()

            st.divider()
            st.subheader("Delete Product")
            if st.button(f"Delete '{prod_row['name']}'", type="secondary"):
                st.session_state.confirm_delete_id = selected_id

            if st.session_state.confirm_delete_id == selected_id:
                st.warning(
                    f"Are you sure you want to permanently delete *{prod_row['name']} ({selected_id})*?"
                )
                col_yes, col_no = st.columns([1, 5])
                if col_yes.button("Confirm Delete", type="primary"):
                    products_df = products_df[products_df["product_id"] != selected_id]
                    save_products(products_df)
                    st.session_state.confirm_delete_id = None
                    st.success("Product deleted.")
                    st.rerun()
                if col_no.button("Cancel"):
                    st.session_state.confirm_delete_id = None
                    st.rerun()

elif page == "Stock Management":
    st.header("Stock Management")
    products_df = load_products()

    if products_df.empty:
        st.info("No products found. Please add products first.")
    else:
        # Low-stock warnings (<= 5)
        low_stock_items = products_df[products_df["stock_quantity"] <= 5]
        if not low_stock_items.empty:
            for _, item in low_stock_items.iterrows():
                st.warning(
                    f"⚠️ Low Stock Alert: *{item['name']} ({item['product_id']})* has only *{item['stock_quantity']}* units left!"
                )

        st.subheader("Add Incoming Stock")
        product_options = {
            f"{row['product_id']} - {row['name']} (Current Stock: {row['stock_quantity']})": row["product_id"]
            for _, row in products_df.iterrows()
        }

        with st.form("add_stock_form", clear_on_submit=True):
            selected_prod_label = st.selectbox("Select Product", list(product_options.keys()))
            add_qty = st.number_input("Quantity to Add", min_value=1, step=1, value=1)
            add_stock_btn = st.form_submit_button("Add Stock")

            if add_stock_btn:
                target_id = product_options[selected_prod_label]
                idx = products_df.index[products_df["product_id"] == target_id][0]
                new_stock = int(products_df.at[idx, "stock_quantity"]) + int(add_qty)
                if new_stock < 0:
                    st.error("Stock cannot be negative.")
                else:
                    products_df.at[idx, "stock_quantity"] = new_stock
                    save_products(products_df)
                    st.success(f"Added {add_qty} units. New stock for {target_id}: {new_stock}.")
                    st.rerun()

        st.subheader("Current Inventory Levels")
        st.dataframe(
            products_df[["product_id", "name", "category", "selling_price", "stock_quantity"]],
            use_container_width=True,
            hide_index=True,
        )


elif page == "Create Bill":
    st.header("Create Customer Bill")
    products_df = load_products()

    if products_df.empty:
        st.info("No products in inventory. Add products before creating a bill.")
    else:
        available_products = products_df[products_df["stock_quantity"] > 0]

        st.subheader("1. Add Items to Bill")
        if available_products.empty:
            st.error("All products are currently out of stock.")
        else:
            prod_map = {
                f"{row['product_id']} - {row['name']} | ₹{row['selling_price']:.2f} (In Stock: {row['stock_quantity']})": row[
                    "product_id"
                ]
                for _, row in available_products.iterrows()
            }

            c1, c2, c3 = st.columns([3, 1, 1])
            chosen_label = c1.selectbox("Select Product", list(prod_map.keys()))
            chosen_id = prod_map[chosen_label]
            chosen_row = products_df[products_df["product_id"] == chosen_id].iloc[0]

            
            already_in_cart = sum(
                item["quantity"] for item in st.session_state.bill_cart if item["product_id"] == chosen_id
            )
            remaining_available = int(chosen_row["stock_quantity"]) - already_in_cart

            bill_qty = c2.number_input("Quantity", min_value=1, step=1, value=1)
            c3.write("")
            c3.write("")
            if c3.button("Add to Bill"):
                if bill_qty <= 0:
                    st.error("Bill quantity must be a positive number.")
                elif bill_qty > remaining_available:
                    st.error(
                        f"Insufficient stock for '{chosen_row['name']}'. Available to add: {remaining_available} units."
                    )
                else:
                    
                    merged_existing = False
                    for item in st.session_state.bill_cart:
                        if item["product_id"] == chosen_id:
                            item["quantity"] += int(bill_qty)
                            item["line_total"] = round(item["quantity"] * item["unit_price"], 2)
                            merged_existing = True
                            break
                    if not merged_existing:
                        st.session_state.bill_cart.append(
                            {
                                "product_id": chosen_id,
                                "product_name": chosen_row["name"],
                                "quantity": int(bill_qty),
                                "unit_price": float(chosen_row["selling_price"]),
                                "line_total": round(int(bill_qty) * float(chosen_row["selling_price"]), 2),
                            }
                        )
                    st.rerun()

        st.divider()
        st.subheader("2. Current Bill Summary & Customer Details")

        if not st.session_state.bill_cart:
            st.info("No items added to the bill yet.")
        else:
            cart_df = pd.DataFrame(st.session_state.bill_cart)
            st.dataframe(cart_df, use_container_width=True, hide_index=True)

            subtotal = float(cart_df["line_total"].sum())
            grand_total = subtotal  # Extendable for tax/discounts if desired

            col_tot1, col_tot2 = st.columns(2)
            col_tot1.metric("Subtotal", f"₹ {subtotal:,.2f}")
            col_tot2.metric("Grand Total", f"₹ {grand_total:,.2f}")

            if st.button("Clear Cart"):
                st.session_state.bill_cart = []
                st.rerun()

            with st.form("confirm_bill_form"):
                cust_col1, cust_col2 = st.columns(2)
                customer_name = cust_col1.text_input("Customer Name *", placeholder="e.g., Rahul Sharma").strip()
                customer_contact = cust_col2.text_input("Contact Number (Optional)", placeholder="e.g., 9876543210").strip()

                confirm_btn = st.form_submit_button("Confirm & Generate Bill", type="primary")

                if confirm_btn:
                    if not customer_name:
                        st.error("Please enter the customer's name.")
                