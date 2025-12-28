import streamlit as st
import pandas as pd
import json

# Razširi stran čez celotno širino
st.set_page_config(
    page_title="HW3 - Web Scraping",
    layout="wide"
)

st.title("Scraped Data Preview")

# Load JSON file
@st.cache_data
def load_data():
    with open("all_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    reviews = pd.DataFrame(data["reviews"])
    products = pd.DataFrame(data["products"])
    testimonials = pd.DataFrame(data["testimonials"])

    # Formatiramo datum v lep prikaz
    if "date" in reviews.columns:
        reviews["date"] = pd.to_datetime(reviews["date"]).dt.strftime("%Y-%m-%d")

    return reviews, products, testimonials

reviews, products, testimonials = load_data()

# -----------------------------------------
# Sidebar Navigation
# -----------------------------------------
st.sidebar.header("Navigation")

page = st.sidebar.radio(
    "Choose a section:",
    ("Products", "Testimonials", "Reviews")
)

# -----------------------------------------
# Page Rendering
# -----------------------------------------

# ============================
# PRODUCTS PAGE
# ============================
if page == "Products":
    st.header("🛒 Products")

    # Capitalize column names
    products_display = products.copy()
    products_display.columns = ["Name", "Description", "Price"]

    # Inject CSS to align only the Price column to the right
    st.markdown("""
        <style>
            table td:nth-child(3), table th:nth-child(3) {
                text-align: right !important;
            }
            table td:nth-child(1), table th:nth-child(1),
            table td:nth-child(2), table th:nth-child(2) {
                text-align: left !important;
            }
        </style>
    """, unsafe_allow_html=True)

    # Render HTML table
    st.write(products_display.to_html(escape=False, index=False), unsafe_allow_html=True)

# ============================
# TESTIMONIALS PAGE
# ============================
elif page == "Testimonials":
    st.header("💬 Testimonials")

    # Pripravimo kopijo in poimenujemo stolpce z veliko začetnico
    testimonials_display = testimonials.copy()
    testimonials_display.columns = ["Author", "Text", "Stars"]

    st.markdown("")
    st.markdown("### Customer Testimonials")

    # Vsak testimonial prikažemo kot "kartico"
    for _, row in testimonials_display.iterrows():
        author = str(row["Author"])
        text = str(row["Text"])
        stars_num = int(row["Stars"])
        stars = "⭐" * stars_num

        # Uporabimo container, da je vizualno ločeno
        with st.container():
            st.markdown(f"**{author}**")
            st.write(text)
            st.markdown(stars)
            st.divider()

# ============================
# REVIEWS PAGE
# ============================
elif page == "Reviews":
    st.header("⭐ Reviews")

    # -------------------------------
    # Month Selection
    # -------------------------------
    months = {
        "January 2023": 1,
        "February 2023": 2,
        "March 2023": 3,
        "April 2023": 4,
        "May 2023": 5,
        "June 2023": 6,
        "July 2023": 7,
        "August 2023": 8,
        "September 2023": 9,
        "October 2023": 10,
        "November 2023": 11,
        "December 2023": 12,
    }

    selected_month = st.selectbox("Select month:", list(months.keys()))

    # Convert date column back to datetime for filtering
    reviews["date"] = pd.to_datetime(reviews["date"])

    # Filter reviews by selected month
    month_number = months[selected_month]
    filtered_reviews = reviews[reviews["date"].dt.month == month_number].copy()

    # Format date back to YYYY-MM-DD for display
    filtered_reviews["date"] = filtered_reviews["date"].dt.strftime("%Y-%m-%d")

    st.subheader(f"Reviews for {selected_month}")

    if filtered_reviews.empty:
        st.info(f"No reviews found for {selected_month}.")
    else:
        # -------------------------------
        # Show table with selected columns
        # -------------------------------
        display_cols = ["date", "text", "rating", "sentiment"]
        if "confidence" in filtered_reviews.columns:
            display_cols.append("confidence")

        st.dataframe(filtered_reviews[display_cols], use_container_width=True)

        # -------------------------------
        # BAR CHART: Positive vs Negative
        # -------------------------------
        import altair as alt

        sentiment_counts = filtered_reviews["sentiment"].value_counts().reset_index()
        sentiment_counts.columns = ["Sentiment", "Count"]

        if "confidence" in filtered_reviews.columns:
            avg_conf = filtered_reviews["confidence"].mean()
            avg_conf_text = f"Average confidence: {avg_conf:.3f}"
        else:
            avg_conf_text = "No confidence scores available"

        st.markdown(f"### 📊 Sentiment Distribution ({avg_conf_text})")

        color_scale = alt.Scale(
            domain=["Positive", "Negative"],
            range=["#4CAF50", "#F44336"]
        )

        chart = (
            alt.Chart(sentiment_counts)
            .mark_bar()
            .encode(
                x=alt.X("Sentiment:N", title="Sentiment", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Count:Q", title="Number of reviews"),
                color=alt.Color("Sentiment:N", scale=color_scale),
                tooltip=["Sentiment", "Count"]
            )
            .properties(width="container", height=300)
        )

        st.altair_chart(chart, use_container_width=True)

        # -------------------------------
        # Summary under the chart
        # -------------------------------
        total_reviews = len(filtered_reviews)
        positive_count = sentiment_counts[sentiment_counts["Sentiment"] == "Positive"]["Count"].sum()
        negative_count = sentiment_counts[sentiment_counts["Sentiment"] == "Negative"]["Count"].sum()

        st.markdown("### Summary")

        col1, col2, col3 = st.columns(3)

        col1.markdown(
            f"""
            <div style="font-size:30px; font-weight:600;">
                Total reviews: {total_reviews}
            </div>
            """,
            unsafe_allow_html=True
        )

        col2.markdown(
            f"""
            <div style="font-size:30px; font-weight:600; color:#F44336;">
                Negative: {negative_count}
            </div>
            """,
            unsafe_allow_html=True
        )

        col3.markdown(
            f"""
            <div style="font-size:30px; font-weight:600; color:#4CAF50;">
                Positive: {positive_count}
            </div>
            """,
            unsafe_allow_html=True
        )

        # Add spacing before Word Cloud
        st.markdown("<div style='margin-top:40px;'></div>", unsafe_allow_html=True)

        # -------------------------------
        # WORD CLOUD
        # -------------------------------
        month_name = selected_month.split()[0]
        st.markdown(f"### ☁️ Word Cloud for {month_name}")

        from wordcloud import WordCloud

        # Combine all review texts
        text_data = " ".join(filtered_reviews["text"].astype(str).tolist())

        # Generate word cloud
        wc = WordCloud(
            width=1200,
            height=600,
            background_color="white",
            colormap="viridis"
        ).generate(text_data)

        # Display without NumPy
        wc_image = wc.to_image()
        st.image(wc_image, width="stretch")
