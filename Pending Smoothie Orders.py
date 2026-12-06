import streamlit as st
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import col, when_matched

st.title("🥤 Pending Smoothie Orders 🥤")
st.write("Orders that need to be filled.")

session = get_active_session()

my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.ORDERS")
    .filter(col("ORDER_FILLED") == False)
    .select(col("ORDER_UID"), col("NAME_ON_ORDER"), col("INGREDIENTS"), col("ORDER_FILLED"))
)

pending_df = my_dataframe.to_pandas()

if not pending_df.empty:
    editable_df = st.data_editor(
        pending_df,
        column_config={
            "ORDER_UID": st.column_config.NumberColumn("Order UID", disabled=True),
        },
        disabled=["NAME_ON_ORDER", "INGREDIENTS"],
        width="stretch",
        key="editable_df",
    )

    submitted = st.button("Submit")

    if submitted:
        og_dataset = session.table("SMOOTHIES.PUBLIC.ORDERS")
        edited_dataset = session.create_dataframe(editable_df)

        try:
            og_dataset.merge(
                edited_dataset,
                og_dataset["ORDER_UID"] == edited_dataset["ORDER_UID"],
                [
                    when_matched().update({
                        "ORDER_FILLED": edited_dataset["ORDER_FILLED"]
                    })
                ],
            )
            st.success("Order(s) Updated!", icon="👍")
        except Exception:
            st.write("Something went wrong.")
else:
    st.success("There are no pending orders right now", icon="👍")