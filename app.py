import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# -------------------------------
# PAGE SETTINGS
# -------------------------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# -------------------------------
# PROFESSIONAL DASHBOARD DESIGN
# -------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }

    h1 {
        color: #17365d;
        font-weight: 800;
    }

    h2, h3 {
        color: #234b70;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #dce5f0;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    }

    div[data-testid="stForm"] {
        background-color: white;
        padding: 20px;
        border: 1px solid #dce5f0;
        border-radius: 12px;
    }

    .stButton button,
    .stFormSubmitButton button {
        border-radius: 8px;
        font-weight: 600;
    }

    div[data-testid="stDataFrame"] {
        background-color: white;
        border-radius: 10px;
    }

    hr {
        border-color: #dce5f0;
    }
    .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #f4f7fb !important;
}

h1 {
    color: #17365d !important;
    font-size: 36px !important;
}

[data-testid="stMetric"] {
    background-color: white !important;
    border: 1px solid #dce5f0 !important;
    padding: 20px !important;
    border-radius: 12px !important;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05) !important;
}
</style>
""", unsafe_allow_html=True)

st.title("💰 Personal Expense Tracker")
st.write("Manage your income and expenses easily.")


# -------------------------------
# DATABASE CONNECTION
# -------------------------------

def get_connection():
    return sqlite3.connect("expenses.db")


# -------------------------------
# CREATE TABLES
# -------------------------------

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL,
            source TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL,
            category TEXT,
            description TEXT
        )
    """)

    # Add date column if it does not exist
    cursor.execute("PRAGMA table_info(income)")
    income_columns = [column[1] for column in cursor.fetchall()]

    if "date" not in income_columns:
        cursor.execute("ALTER TABLE income ADD COLUMN date TEXT")

    cursor.execute("PRAGMA table_info(expenses)")
    expense_columns = [column[1] for column in cursor.fetchall()]

    if "date" not in expense_columns:
        cursor.execute("ALTER TABLE expenses ADD COLUMN date TEXT")

    conn.commit()
    conn.close()


# -------------------------------
# ADD INCOME
# -------------------------------

def add_income(amount, source, income_date):
    conn = get_connection()

    conn.execute("""
        INSERT INTO income (amount, source, date)
        VALUES (?, ?, ?)
    """, (amount, source, income_date))

    conn.commit()
    conn.close()


# -------------------------------
# ADD EXPENSE
# -------------------------------

def add_expense(amount, category, description, expense_date):
    conn = get_connection()

    conn.execute("""
        INSERT INTO expenses (amount, category, description, date)
        VALUES (?, ?, ?, ?)
    """, (amount, category, description, expense_date))

    conn.commit()
    conn.close()


# -------------------------------
# EDIT INCOME
# -------------------------------

def update_income(transaction_id, amount, source, income_date):
    conn = get_connection()

    conn.execute("""
        UPDATE income
        SET amount = ?, source = ?, date = ?
        WHERE id = ?
    """, (amount, source, income_date, transaction_id))

    conn.commit()
    conn.close()


# -------------------------------
# DELETE INCOME
# -------------------------------

def delete_income(transaction_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM income WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()


# -------------------------------
# EDIT EXPENSE
# -------------------------------

def update_expense(transaction_id, amount, category, description, expense_date):
    conn = get_connection()

    conn.execute("""
        UPDATE expenses
        SET amount = ?, category = ?, description = ?, date = ?
        WHERE id = ?
    """, (amount, category, description, expense_date, transaction_id))

    conn.commit()
    conn.close()


# -------------------------------
# DELETE EXPENSE
# -------------------------------

def delete_expense(transaction_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()


# -------------------------------
# GET DATA
# -------------------------------

def get_income():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM income ORDER BY id DESC",
        conn
    )
    conn.close()
    return df


def get_expenses():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM expenses ORDER BY id DESC",
        conn
    )
    conn.close()
    return df


# -------------------------------
# INITIALIZE DATABASE
# -------------------------------

create_tables()

income_df = get_income()
expenses_df = get_expenses()

total_income = income_df["amount"].sum()
total_expenses = expenses_df["amount"].sum()
balance = total_income - total_expenses


# -------------------------------
# FINANCIAL SUMMARY
# -------------------------------

st.header("📊 Financial Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Total Income", f"₹{total_income:,.2f}")
col2.metric("Total Expenses", f"₹{total_expenses:,.2f}")
col3.metric("Remaining Balance", f"₹{balance:,.2f}")

st.divider()


# -------------------------------
# ADD INCOME
# -------------------------------

st.header("➕ Add Income")

with st.form("income_form"):
    income_amount = st.number_input(
        "Income Amount (₹)",
        min_value=0.0,
        step=100.0
    )

    income_source = st.text_input("Income Source")

    income_date = st.date_input(
        "Income Date",
        value=date.today()
    )

    income_submit = st.form_submit_button("Add Income")

    if income_submit:
        if income_amount > 0 and income_source.strip():
            add_income(
                income_amount,
                income_source.strip(),
                income_date.isoformat()
            )
            st.success("Income added successfully!")
            st.rerun()
        else:
            st.error("Enter a valid amount and income source.")


st.divider()


# -------------------------------
# ADD EXPENSE
# -------------------------------

st.header("➖ Add Expense")

with st.form("expense_form"):
    expense_amount = st.number_input(
        "Expense Amount (₹)",
        min_value=0.0,
        step=50.0
    )

    expense_category = st.selectbox(
        "Expense Category",
        [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Bills",
            "Entertainment",
            "Health",
            "Other"
        ]
    )

    expense_description = st.text_input("Expense Description")

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    expense_submit = st.form_submit_button("Add Expense")

    if expense_submit:
        if expense_amount > 0:
            add_expense(
                expense_amount,
                expense_category,
                expense_description.strip(),
                expense_date.isoformat()
            )
            st.success("Expense added successfully!")
            st.rerun()
        else:
            st.error("Enter an amount greater than zero.")


st.divider()


# -------------------------------
# INCOME HISTORY
# -------------------------------

st.header("📥 Income History")

if not income_df.empty:
    income_display = income_df.copy()
    income_display["date"] = income_display["date"].fillna(
        "Date not recorded"
    )

    st.dataframe(
        income_display,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("✏️ Edit or Delete Income")

    income_ids = income_df["id"].tolist()

    selected_income_id = st.selectbox(
        "Select an income transaction",
        income_ids,
        format_func=lambda x: (
            f"ID {x} - "
            f"{income_df.loc[income_df['id'] == x, 'source'].iloc[0]} "
            f"(₹{income_df.loc[income_df['id'] == x, 'amount'].iloc[0]:,.2f})"
        ),
        key="selected_income"
    )

    selected_income = income_df[
        income_df["id"] == selected_income_id
    ].iloc[0]

    # EDIT INCOME
    with st.form("edit_income_form"):
        st.write("Edit selected income")

        new_income_amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=float(selected_income["amount"]),
            key="edit_income_amount"
        )

        new_income_source = st.text_input(
            "Income Source",
            value=str(selected_income["source"] or ""),
            key="edit_income_source"
        )

        old_income_date = pd.to_datetime(
            selected_income["date"],
            errors="coerce"
        )

        default_income_date = (
            old_income_date.date()
            if pd.notna(old_income_date)
            else date.today()
        )

        new_income_date = st.date_input(
            "Income Date",
            value=default_income_date,
            key="edit_income_date"
        )

        edit_income_submit = st.form_submit_button("Save Income Changes")

        if edit_income_submit:
            if new_income_source.strip():
                update_income(
                    selected_income_id,
                    new_income_amount,
                    new_income_source.strip(),
                    new_income_date.isoformat()
                )
                st.success("Income updated successfully!")
                st.rerun()
            else:
                st.error("Income source cannot be empty.")

    # DELETE INCOME
    confirm_income_delete = st.checkbox(
        "I confirm that I want to delete this income",
        key="confirm_income_delete"
    )

    if st.button("🗑️ Delete Selected Income", key="delete_income"):
        if confirm_income_delete:
            delete_income(selected_income_id)
            st.success("Income deleted successfully!")
            st.rerun()
        else:
            st.warning("Please confirm before deleting.")


else:
    st.info("No income records available yet.")


st.divider()


# -------------------------------
# EXPENSE HISTORY
# -------------------------------

st.header("📤 Expense History")

if not expenses_df.empty:
    expense_display = expenses_df.copy()
    expense_display["date"] = expense_display["date"].fillna(
        "Date not recorded"
    )

    st.dataframe(
        expense_display,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("✏️ Edit or Delete Expense")

    expense_ids = expenses_df["id"].tolist()

    selected_expense_id = st.selectbox(
        "Select an expense transaction",
        expense_ids,
        format_func=lambda x: (
            f"ID {x} - "
            f"{expenses_df.loc[expenses_df['id'] == x, 'category'].iloc[0]} "
            f"(₹{expenses_df.loc[expenses_df['id'] == x, 'amount'].iloc[0]:,.2f})"
        ),
        key="selected_expense"
    )

    selected_expense = expenses_df[
        expenses_df["id"] == selected_expense_id
    ].iloc[0]

    # EDIT EXPENSE
    with st.form("edit_expense_form"):
        st.write("Edit selected expense")

        new_expense_amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=float(selected_expense["amount"]),
            key="edit_expense_amount"
        )

        categories = [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Bills",
            "Entertainment",
            "Health",
            "Other"
        ]

        old_category = selected_expense["category"]

        category_index = (
            categories.index(old_category)
            if old_category in categories
            else 0
        )

        new_expense_category = st.selectbox(
            "Expense Category",
            categories,
            index=category_index,
            key="edit_expense_category"
        )

        new_expense_description = st.text_input(
            "Description",
            value=str(selected_expense["description"] or ""),
            key="edit_expense_description"
        )

        old_expense_date = pd.to_datetime(
            selected_expense["date"],
            errors="coerce"
        )

        default_expense_date = (
            old_expense_date.date()
            if pd.notna(old_expense_date)
            else date.today()
        )

        new_expense_date = st.date_input(
            "Expense Date",
            value=default_expense_date,
            key="edit_expense_date"
        )

        edit_expense_submit = st.form_submit_button(
            "Save Expense Changes"
        )

        if edit_expense_submit:
            update_expense(
                selected_expense_id,
                new_expense_amount,
                new_expense_category,
                new_expense_description.strip(),
                new_expense_date.isoformat()
            )
            st.success("Expense updated successfully!")
            st.rerun()

    # DELETE EXPENSE
    confirm_expense_delete = st.checkbox(
        "I confirm that I want to delete this expense",
        key="confirm_expense_delete"
    )

    if st.button("🗑️ Delete Selected Expense", key="delete_expense"):
        if confirm_expense_delete:
            delete_expense(selected_expense_id)
            st.success("Expense deleted successfully!")
            st.rerun()
        else:
            st.warning("Please confirm before deleting.")


else:
    st.info("No expense records available yet.")


st.divider()


# -------------------------------
# EXPENSE CATEGORY CHART
# -------------------------------

st.header("📊 Expenses by Category")

if not expenses_df.empty:
    category_summary = (
        expenses_df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(category_summary)
else:
    st.info("Add expenses to see your category chart.")


st.divider()


# -------------------------------
# MONTHLY FINANCIAL REPORT
# -------------------------------

st.header("📅 Monthly Financial Report")

income_report = income_df.copy()
expense_report = expenses_df.copy()

income_report["date"] = pd.to_datetime(
    income_report["date"],
    errors="coerce"
)

expense_report["date"] = pd.to_datetime(
    expense_report["date"],
    errors="coerce"
)

income_report = income_report.dropna(subset=["date"])
expense_report = expense_report.dropna(subset=["date"])

if not income_report.empty or not expense_report.empty:

    income_report["month"] = (
        income_report["date"].dt.to_period("M").astype(str)
    )

    expense_report["month"] = (
        expense_report["date"].dt.to_period("M").astype(str)
    )

    monthly_income = (
        income_report.groupby("month")["amount"].sum()
    )

    monthly_expenses = (
        expense_report.groupby("month")["amount"].sum()
    )

    monthly_report = pd.DataFrame({
        "Income": monthly_income,
        "Expenses": monthly_expenses
    }).fillna(0)

    monthly_report = monthly_report.sort_index()

    st.subheader("Monthly Income vs Expenses")
    st.line_chart(monthly_report)

    st.subheader("Monthly Report Details")
    st.dataframe(
        monthly_report,
        use_container_width=True
    )

else:
    st.info("Add dated income or expenses to see your monthly report.")


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "Personal Expense Tracker | "
    "Built using Python, Streamlit and SQLite"
)