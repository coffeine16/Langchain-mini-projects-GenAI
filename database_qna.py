import streamlit as st
from dotenv import load_dotenv
import sqlite3
import os

from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent, SQLDatabaseToolkit

load_dotenv()

# --- Database Setup ---
# This part remains the same, creating our sample database
db_file = "retail.db"
if not os.path.exists(db_file):
    print(f"Database '{db_file}' not found. Creating and populating it.")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE t_shirts (
        t_shirt_id INTEGER PRIMARY KEY, brand TEXT, color TEXT, size TEXT,
        price INTEGER, stock_quantity INTEGER
    );""")
    cursor.execute("""
    INSERT INTO t_shirts (brand, color, size, price, stock_quantity) VALUES
        ('Nike', 'White', 'M', 2500, 50), ('Adidas', 'Black', 'L', 2800, 30),
        ('Puma', 'Red', 'S', 2200, 60), ('Nike', 'Blue', 'L', 2600, 25),
        ('Adidas', 'White', 'S', 2700, 70), ('Puma', 'Black', 'M', 2300, 45);
    """)
    conn.commit()
    conn.close()

# --- Agent Creation Function ---
# We use @st.cache_resource to create and cache the agent.
# This ensures the agent is only created once, making the app fast.
@st.cache_resource
def get_sql_agent():
    """Creates and returns the SQL agent."""
    llm = ChatGroq(model="llama3-70b-8192", temperature=0)
    db = SQLDatabase.from_uri(f"sqlite:///{db_file}")
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    
    agent_executor = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        agent_type="zero-shot-react-description",
        verbose=True,
        handle_parsing_errors=True
    )
    return agent_executor

# --- Streamlit App Interface ---

st.title("👕 Retail Database Q&A")
st.write("Ask a question about our t-shirt inventory, and the AI agent will query the database for you.")

# Get the agent
agent_executor = get_sql_agent()

# Input for the user's question
question = st.text_input("Your Question", key="question_input", placeholder="e.g., How many Nike t-shirts do we have?")

# Button to trigger the analysis
if st.button("Ask the Agent", key="ask_button"):
    if question:
        with st.spinner("The agent is thinking..."):
            # We display the agent's thought process in an expander
            with st.expander("Show Agent's Thought Process"):
                st.write("Agent is running...")
                response = agent_executor.invoke({"input": question})
                # The verbose output will naturally print to the console/terminal
                # For the UI, we just show the final answer.
            
            st.success("Here is the answer:")
            st.write(response["output"])
    else:
        st.warning("Please enter a question.")