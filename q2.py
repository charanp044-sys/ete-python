
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="S",
    layout="wide"
)

st.title("Student Performance Analysis Dashboard")
st.write("Interactive analysis of student academic performance")

# 2. LOAD DATASET
@st.cache_data
def load_data():
    df = pd.read_csv('E:/ETE PYTHON/StudentPerformanceFactors.csv')

    # Handle missing values
    for col in df.select_dtypes(include=np.number).columns:
        df[col] = df[col].fillna(df[col].median())

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].fillna(
            df[col].mode()[0]
        )

    return df

df = load_data()

# 3. CREATE PERFORMANCE CATEGORY
def performance(score):
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Needs Improvement"

df["Performance_Category"] = df["Exam_Score"].apply(
    performance
)

# 4. SIDEBAR FILTERS
st.sidebar.header("Student Filters")

gender = st.sidebar.selectbox(
    "Select Gender",
    ["All"] + sorted(df["Gender"].unique().tolist())
)

parental = st.sidebar.selectbox(
    "Parental Involvement",
    ["All"] + sorted(
        df["Parental_Involvement"].unique().tolist()
    )
)

resources = st.sidebar.selectbox(
    "Access to Resources",
    ["All"] + sorted(
        df["Access_to_Resources"].unique().tolist()
    )
)

motivation = st.sidebar.selectbox(
    "Motivation Level",
    ["All"] + sorted(
        df["Motivation_Level"].unique().tolist()
    )
)
# 5. APPLY FILTERS
filtered_df = df.copy()

if gender != "All":
    filtered_df = filtered_df[
        filtered_df["Gender"] == gender
    ]

if parental != "All":
    filtered_df = filtered_df[
        filtered_df["Parental_Involvement"] == parental
    ]

if resources != "All":
    filtered_df = filtered_df[
        filtered_df["Access_to_Resources"] == resources
    ]

if motivation != "All":
    filtered_df = filtered_df[
        filtered_df["Motivation_Level"] == motivation
    ]

# 6. OVERALL STUDENT STATISTICS

st.subheader(" Overall Student Statistics")

if len(filtered_df) > 0:

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Students",
        len(filtered_df)
    )

    col2.metric(
        "Average Exam Score",
        round(filtered_df["Exam_Score"].mean(), 2)
    )

    col3.metric(
        "Average Attendance",
        str(round(filtered_df["Attendance"].mean(), 2)) + "%"
    )

    col4.metric(
        "Average Study Hours",
        round(filtered_df["Hours_Studied"].mean(), 2)
    )

    # 7. BAR CHART - GENDER
    st.subheader("1. Average Exam Score Based on Gender")

    gender_score = filtered_df.groupby(
        "Gender"
    )["Exam_Score"].mean()

    fig1, ax1 = plt.subplots()

    ax1.bar(
        gender_score.index,
        gender_score.values
    )

    ax1.set_xlabel("Gender")
    ax1.set_ylabel("Average Exam Score")
    ax1.set_title("Average Exam Score by Gender")

    st.pyplot(fig1)
    plt.close(fig1)
   
    # 8. PIE CHART - PERFORMANCE
    st.subheader("2. Student Performance Distribution")

    performance_count = filtered_df[
        "Performance_Category"
    ].value_counts()

    fig2, ax2 = plt.subplots()

    ax2.pie(
        performance_count.values,
        labels=performance_count.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax2.set_title("Performance Categories")

    st.pyplot(fig2)
    plt.close(fig2)

    # 9. HISTOGRAM - EXAM SCORES
    st.subheader("3. Distribution of Examination Scores")

    fig3, ax3 = plt.subplots()

    ax3.hist(
        filtered_df["Exam_Score"],
        bins=15,
        edgecolor="black"
    )

    ax3.set_xlabel("Exam Score")
    ax3.set_ylabel("Number of Students")
    ax3.set_title("Distribution of Exam Scores")

    st.pyplot(fig3)
    plt.close(fig3)

    # 10. SCATTER PLOT
    st.subheader("4. Study Hours vs Exam Scores")

    fig4, ax4 = plt.subplots()

    ax4.scatter(
        filtered_df["Hours_Studied"],
        filtered_df["Exam_Score"],
        alpha=0.5
    )

    ax4.set_xlabel("Hours Studied")
    ax4.set_ylabel("Exam Score")
    ax4.set_title("Relationship Between Study Hours and Exam Scores")

    st.pyplot(fig4)
    plt.close(fig4)


    # 11. COMPARATIVE SUMMARY TABLE
    st.subheader(
        "5. Average Exam Score by Parental Involvement"
    )

    summary = filtered_df.groupby(
        "Parental_Involvement"
    ).agg(
        Average_Exam_Score=("Exam_Score", "mean"),
        Total_Students=("Exam_Score", "count")
    ).reset_index()

    summary["Average_Exam_Score"] = summary[
        "Average_Exam_Score"
    ].round(2)

    summary = summary.rename(
        columns={
            "Parental_Involvement": "Parental Involvement",
            "Average_Exam_Score": "Average Exam Score",
            "Total_Students": "Total Students"
        }
    )

    st.dataframe(
        summary,
        use_container_width=True
    )

    # 12. DISPLAY FILTERED DATA
    with st.expander("View Filtered Student Dataset"):
        st.dataframe(
            filtered_df,
            use_container_width=True
        )

else:
    st.warning("No students found for the selected filters.")

# 13. FOOTER
st.markdown("---")
st.caption("Student Performance Analysis | Python | Streamlit | Pandas | NumPy | Matplotlib")
