import streamlit as st
from snowflake.snowpark.functions import col

st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smoothie!")

name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

cnx = st.connection("snowflake")
session = cnx.session()

my_dataframe = (
session.table("smoothies.public.fruit_options")
.select(col("FRUIT_NAME"))
)

ingredients_list = st.multiselect(
"Choose up to 5 ingredients:",
my_dataframe,
max_selections=5,
)

if ingredients_list:
ingredients_string = ""
for fruit_chosen in ingredients_list:
    ingredients_string += fruit_chosen + " "

safe_ingredients = ingredients_string.strip().replace("'", "''")
safe_name = name_on_order.strip().replace("'", "''")

my_insert_stmt = f"""
    insert into smoothies.public.orders(name_on_order, ingredients)
    values ('{safe_name}', '{safe_ingredients}')
"""

if st.button("Submit Order"):
    session.sql(my_insert_stmt).collect()
    st.success(f"Your Smoothie is ordered, {name_on_order}!", icon="✅")
