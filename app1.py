import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

# PAGE CONFIG
st.set_page_config(
    page_title="Finance Manager",
    page_icon="💰",
    layout="wide"
)

# SUPABASE CONNECTION
if "supabase" not in st.session_state:
    st.session_state.supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = st.session_state.supabase
# AUTHENTICATION

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.logged_in:

    st.title("💰 FinanceVista")
    st.subheader("Welcome! Please Login or Sign Up")

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                if response.session and response.user:
                    supabase.auth.set_session(
                        response.session.access_token,
                        response.session.refresh_token
                    )
                    st.session_state.user = response.user
                    st.session_state.logged_in = True
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Login failed. Please try again.")

            except Exception as e:
                st.error(f"Login failed: {e}")

    with signup_tab:
        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Account"):
            try:
                response = supabase.auth.sign_up({
                    "email": new_email,
                    "password": new_password
                })

                if response.session and response.user:
                    supabase.auth.set_session(response.session.access_token, response.session.refresh_token)
                    st.session_state.user=response.user
                    st.session_state.logged_in = True
                    st.success("Account created!")
                    st.rerun()
                else:
                    st.success(
                        "Account created! Please verify your email, "
                        "then login."
                    )

            except Exception as e:
                st.error(f"Signup failed: {e}")

    st.stop()

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background: #100D20;
    color: white;
}

[data-testid="stHeader"] {
    background: #100D20;
}

section[data-testid="stSidebar"] {
    background: #17132E;
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

h1, h2, h3 {
    color: white !important;
}

[data-testid="stMetric"] {
    background: #211B3B;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #49366D;
}

[data-testid="stMetricLabel"] {
    color: #B9AEDB !important;
}

[data-testid="stMetricValue"] {
    color: white !important;
}

.stButton > button {
    background: #9139D5;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: bold;
}

.stButton > button:hover {
    background: #A855F7;
    color: white;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #211B3B !important;
    color: white !important;
    border: 1px solid #7257D5 !important;
}

[data-baseweb="select"] > div {
    background: #211B3B;
    color: white;
    border-color: #7257D5;
}

[data-testid="stDataFrame"] {
    background: #211B3B;
}

hr {
    border-color: #49366D;
}
/* Show complete amount in metric cards */
[data-testid="stMetric"] {
    min-width: 0 !important;
    overflow: visible !important;
    padding: 18px 12px !important;
}

[data-testid="stMetricValue"] {
    font-size: 25px !important;
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

[data-testid="stMetricValue"] div {
    font-size: 25px !important;
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

</style>
""", unsafe_allow_html=True)

# LOAD DATA FROM SUPABASE

def load_data():

    if st.session_state.user is None:
        return pd.DataFrame()

    response = (
        supabase.table("transactions")
        .select("*")
        .eq("user_id", st.session_state.user.id)
        .order("date", desc=True)
        .execute()
    )

    data = pd.DataFrame(response.data)

    if not data.empty:
        data["date_dt"] = pd.to_datetime(
            data["date"], errors="coerce"
        )

    return data


if (
    not st.session_state.logged_in
    or st.session_state.user is None
):
    st.stop()

df = load_data()


# SIDEBAR
st.sidebar.title("💰 FinanceVista")
st.sidebar.markdown("---")

st.sidebar.subheader("Welcome!")
st.sidebar.write("Manage your personal finance easily.")
if st.session_state.user is not None:
    st.sidebar.write(
        f"Logged in: {st.session_state.user.email}"
    )
else:
    st.sidebar.write("Not logged in.")
    st.stop()

if st.sidebar.button("Logout"):
    supabase.auth.sign_out()
    st.session_state.logged_in = False
    st.session_state.user = None
    st.rerun()
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Transaction", "Manage Transactions"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Track your income and expenses and understand your spending habits."
)


# DASHBOARD
if page == "Dashboard":

    st.title("💰 Finance Dashboard")
    st.caption("Manage your money. Track your spending. Save smarter.")

    st.markdown("---")

    # FILTERS
    st.subheader("📅 Filter Transactions")

    filter_type = st.selectbox(
        "Select Filter",
        ["All Time", "Monthly", "Yearly"]
    )

    filtered_df = df.copy()

    if not df.empty:

        if filter_type == "Monthly":

            months = sorted(
                df["date_dt"].dropna().dt.strftime("%Y-%m").unique(),
                reverse=True
            )

            if months:
                selected_month = st.selectbox(
                    "Select Month",
                    months,
                    format_func=lambda x: pd.to_datetime(x).strftime("%B %Y")
                )

                filtered_df = df[
                    df["date_dt"].dt.strftime("%Y-%m") == selected_month
                ]

        elif filter_type == "Yearly":

            years = sorted(
                df["date_dt"].dropna().dt.year.unique(),
                reverse=True
            )

            if len(years) > 0:
                selected_year = st.selectbox(
                    "Select Year",
                    [int(y) for y in years]
                )

                filtered_df = df[
                    df["date_dt"].dt.year == selected_year
                ]

    st.markdown("---")

    # FINANCIAL SUMMARY
    st.subheader("📊 Financial Overview")

    if not filtered_df.empty:

        income = filtered_df[
            filtered_df["type"] == "Income"
        ]["amount"].sum()

        expense = filtered_df[
            filtered_df["type"] == "Expense"
        ]["amount"].sum()

        balance = income - expense

        total_transactions = len(filtered_df)

    else:
        income = 0
        expense = 0
        balance = 0
        total_transactions = 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Total Balance", f"₹{balance:,.0f}")
    col2.metric("💵 Total Income", f"₹{income:,.0f}")
    col3.metric("💸 Total Expenses", f"₹{expense:,.0f}")
    col4.metric("📝 Transactions", total_transactions)

    st.markdown("---")

    # CHARTS
    left, right = st.columns([1.4, 1])

    with left:

        st.subheader("📈 Monthly Spending")
        if not filtered_df.empty:
            expense_data = filtered_df[
            filtered_df["type"] == "Expense"
            ].copy()

        else:
            expense_data = pd.DataFrame(
            columns=["type", "category", "amount", "date_dt"]
            )

        if not expense_data.empty:

            expense_data = expense_data.dropna(
                subset=["date_dt"]
            )

            expense_data["Month"] = expense_data[
                "date_dt"
            ].dt.strftime("%b %Y")

            monthly = expense_data.groupby(
                "Month"
            )["amount"].sum().reset_index()

            monthly["sort_date"] = pd.to_datetime(
                monthly["Month"], format="%b %Y"
            )

            monthly = monthly.sort_values("sort_date")

            fig = px.bar(
                monthly,
                x="Month",
                y="amount",
                text_auto=True,
                color_discrete_sequence=["#9139D5"]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#211B3B",
                plot_bgcolor="#211B3B",
                font_color="white",
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No expense data available.")

    with right:

        st.subheader("🍩 Expenses by Category")

        if not expense_data.empty:

            category_total = expense_data.groupby(
                "category"
            )["amount"].sum().reset_index()

            fig = px.pie(
                category_total,
                names="category",
                values="amount",
                hole=0.55,
                color_discrete_sequence=[
                    "#9139D5",
                    "#7257D5",
                    "#B66DFF",
                    "#563A9C",
                    "#D69BFF"
                ]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#211B3B",
                font_color="white",
                legend_title_text=""
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No expense data available.")

    st.markdown("---")

    # RECENT TRANSACTIONS
    st.subheader("📋 Recent Transactions")

    if not filtered_df.empty:

        recent = filtered_df.head(5).copy()

        recent["amount"] = recent["amount"].apply(
            lambda x: f"₹{x:,.2f}"
        )

        st.dataframe(
            recent[
                ["id", "type", "category", "amount", "date", "description"]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No transactions available. Add your first transaction!")


# ADD TRANSACTION PAGE
elif page == "Add Transaction":

    st.title("➕ Add New Transaction")
    st.caption("Record your income and expenses.")

    with st.form("transaction_form"):

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        category = st.selectbox(
            "Category",
            ["Salary", "Food", "Shopping", "Travel",
             "Education", "Other"]
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        date = st.date_input("Date")

        description = st.text_input("Description")

        submit = st.form_submit_button("Add Transaction")

        if submit:

            if amount > 0:

                supabase.table("transactions").insert({
                    "user_id": st.session_state.user.id,
                    "type": transaction_type,
                    "category": category,
                    "amount": amount,
                    "date": str(date),
                    "description": description
                }).execute()

                st.success("Transaction added successfully!")
                st.rerun()

            else:
                st.error("Please enter an amount greater than zero.")


# MANAGE TRANSACTIONS
elif page == "Manage Transactions":

    st.title("📝 Manage Transactions")
    st.caption("Edit or delete your existing transactions.")

    if not df.empty:

        st.dataframe(
            df.drop(columns=["date_dt"]),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")

        st.subheader("✏️ Edit Transaction")

        transaction_ids = df["id"].tolist()

        selected_id = st.selectbox(
            "Select Transaction ID",
            transaction_ids
        )

        record = df[df["id"] == selected_id].iloc[0]

        categories = [
            "Salary", "Food", "Shopping",
            "Travel", "Education", "Other"
        ]

        types = ["Income", "Expense"]

        with st.form(f"edit_form_{selected_id}"):

            new_type = st.selectbox(
                "Transaction Type",
                types,
                index=types.index(record["type"])
            )

            new_category = st.selectbox(
                "Category",
                categories,
                index=(
                    categories.index(record["category"])
                    if record["category"] in categories else 0
                )
            )

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.0,
                value=float(record["amount"]),
                step=100.0
            )

            new_date = st.date_input(
                "Date",
                value=(
                    record["date_dt"].date()
                    if pd.notna(record["date_dt"])
                    else pd.Timestamp.today().date()
                )
            )

            new_description = st.text_input(
                "Description",
                value=record["description"] or ""
            )

            update = st.form_submit_button("Update Transaction")

            if update:

                if new_amount > 0:

                    supabase.table("transactions").update({
                    "type": new_type,
                    "category": new_category,
                    "amount": new_amount,
                    "date": str(new_date),
                    "description": new_description
                    }).eq("id", selected_id).eq("user_id", st.session_state.user.id).execute()
                    st.success("Transaction updated successfully!")
                    st.rerun()
                else:
                    st.error("Amount must be greater than zero.")

        st.markdown("---")

        st.subheader("🗑️ Delete Transaction")

        confirm = st.checkbox(
            f"Confirm deletion of Transaction ID {selected_id}"
        )

        if st.button("Delete Transaction"):

            if confirm:

                supabase.table("transactions").delete() \
                .eq("id", selected_id).eq("user_id", st.session_state.user.id).execute()



                st.success("Transaction deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No transactions available to manage.")
