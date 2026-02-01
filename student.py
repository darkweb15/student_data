import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO

# -------------------------------
# PAGE CONFIG & UI THEME
# -------------------------------
st.set_page_config(
    page_title="Academic Performance Insights",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
body {
    background-color: #f5f7fb;
}
.big-title {
    font-size: 40px;
    font-weight: bold;
    color: #2c3e50;
}
.sub-title {
    font-size: 18px;
    color: #34495e;
}
.card {
    background-color: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">📊 Academic Performance Insights</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">End-to-End Student Data Analysis using Pandas, Matplotlib & Streamlit</div>', unsafe_allow_html=True)
st.divider()

# -------------------------------
# STEP 0: CREATE DATASET
# -------------------------------
np.random.seed(42)

data = {
    "Rno": list(range(1, 46)) + [10, 15, 20, 25, 30],
    "Name": [
        "Suman","Ravi","Sunil","Kiran","Suresh","Anil","Sneha","Pavan","Sonia","Varun",
        "Rohan","Simran","Nitin","Sanjay","Karthik","Srilatha","Arjun","Swathi","Mohan","Sumanth",
        "Naveen","Deepak","Srinivas","Rakesh","Sowmya","Rahul","Suman","Kalyan","Neha","Siddharth",
        "Sandeep","Bhavya","Suman","Harsha","Sanjana","Vivek","Sravan","Divya","Shyam","Suman",
        "Ajay","Sonia","Pranav","Srujana","Lokesh"
    ] + ["Ravi","Sunil","Kiran","Sneha","Pavan"],
    "Gender": ["M","M","M","M","M","M","F","M","F","M"] * 5,
    "S1": np.random.randint(35, 100, 50),
    "S2": np.random.randint(35, 100, 50),
    "S3": np.random.randint(35, 100, 50)
}

df = pd.DataFrame(data)

# Introduce missing values
df.loc[2, "S2"] = np.nan
df.loc[8, "S3"] = np.nan
df.loc[15, "S1"] = np.nan

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------
st.sidebar.title("🎛 Filters")
gender_filter = st.sidebar.multiselect(
    "Select Gender",
    options=df["Gender"].unique(),
    default=df["Gender"].unique()
)

filtered_df = df[df["Gender"].isin(gender_filter)]

# -------------------------------
# STEP 1: DATA PREPARATION
# -------------------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("📋 Raw Student Data")
st.dataframe(filtered_df, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("🔟 First 10 Students")
st.dataframe(filtered_df.head(10), use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("👩 Female Students")
    st.dataframe(df[df["Gender"] == "F"], use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🧑 Male Students (S1 Ascending)")
    st.dataframe(
        df[df["Gender"] == "M"][["Name", "S1"]].sort_values(by="S1"),
        use_container_width=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# STEP 2: DATA TRANSFORMATION
# -------------------------------
df[["S1", "S2", "S3"]] = df[["S1", "S2", "S3"]].fillna(df[["S1", "S2", "S3"]].mean())

df["Total Marks"] = df["S1"] + df["S2"] + df["S3"]
df["Percentage"] = (df["Total Marks"] / 300) * 100

def grade(p):
    if p >= 80:
        return "A"
    elif p >= 60:
        return "B"
    elif p >= 40:
        return "C"
    else:
        return "FAIL"

df["Grade"] = df["Percentage"].apply(grade)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("🧮 Final Cleaned & Transformed Data")
st.dataframe(df, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# STEP 3: DATA VISUALIZATION
# -------------------------------
st.subheader("📈 Performance Visualizations")

v1, v2 = st.columns(2)

with v1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.write("### Average Percentage by Gender")
    gender_avg = df.groupby("Gender")["Percentage"].mean()
    fig1, ax1 = plt.subplots()
    gender_avg.plot(kind="bar", ax=ax1)
    ax1.set_ylabel("Percentage")
    ax1.set_xlabel("Gender")
    st.pyplot(fig1)
    st.markdown('</div>', unsafe_allow_html=True)

with v2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.write("### PASS vs FAIL Distribution")
    pass_fail = df["Grade"].apply(lambda x: "PASS" if x != "FAIL" else "FAIL").value_counts()
    fig2, ax2 = plt.subplots()
    pass_fail.plot(kind="pie", autopct="%1.1f%%", ax=ax2)
    ax2.set_ylabel("")
    st.pyplot(fig2)
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# STEP 4: EXCEL DOWNLOAD (FIXED)
# -------------------------------
st.subheader("⬇️ Download Excel Report")

@st.cache_data
def convert_excel(dataframe):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="Student_Report")
    return output.getvalue()

excel_data = convert_excel(df)

st.download_button(
    label="📥 Download Academic Performance Report (Excel)",
    data=excel_data,
    file_name="Academic_Performance_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.success("✅ Application executed successfully!")
st.caption("Built with ❤️ using Python, Pandas, Matplotlib & Streamlit")
