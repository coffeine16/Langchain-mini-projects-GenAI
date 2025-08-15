import streamlit as st
from dotenv import load_dotenv
import os
import tempfile
import sqlite3
import pandas as pd
from typing import List, Dict, Any

# --- Core LangChain Imports ---
from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent, SQLDatabaseToolkit
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.prompts import (
    ChatPromptTemplate,
    FewShotPromptTemplate,
    MessagesPlaceholder,
    PromptTemplate,
    SystemMessagePromptTemplate,
)
from langchain_core.example_selectors import SemanticSimilarityExampleSelector

# Load API keys from .env file
load_dotenv()

# --- Component 1: The Database Detective ---
class DatabaseAnalyzer:
    """
    Analyzes the database to create a detailed "map" of its structure,
    including tables, columns, relationships, and sample data.
    """
    def __init__(self, db_path: str):
        self.db_path = db_path

    def analyze(self) -> Dict[str, Any]:
        """Performs the deep schema analysis."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        schema_info = {'tables': {}, 'relationships': []}
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            
            cursor.execute(f"SELECT * FROM {table} LIMIT 3")
            sample_rows = cursor.fetchall()
            
            schema_info['tables'][table] = {
                'columns': [{'name': col[1], 'type': col[2]} for col in columns],
                'sample_data': sample_rows
            }
            
            cursor.execute(f"PRAGMA foreign_key_list({table})")
            fks = cursor.fetchall()
            for fk in fks:
                schema_info['relationships'].append({
                    'from_table': table, 'from_column': fk[3],
                    'to_table': fk[2], 'to_column': fk[4]
                })
        
        conn.close()
        return schema_info

# --- Component 2: The Dynamic Study Guide Generator ---
class DynamicExampleGenerator:
    """
    Takes the database "map" and programmatically generates a high-quality,
    schema-aware "study guide" (few-shot examples) for the AI.
    """
    def __init__(self, schema_info: Dict[str, Any]):
        self.schema_info = schema_info

    def generate(self) -> List[Dict[str, str]]:
        """Generates a list of question-and-SQL-query pairs."""
        examples = []
        tables = self.schema_info['tables']
        
        for table_name, table_info in tables.items():
            examples.append({
                "input": f"How many records are in the {table_name} table?",
                "query": f"SELECT COUNT(*) FROM {table_name};"
            })
            
            # Find a good column for aggregation examples
            numeric_col = next((c['name'] for c in table_info['columns'] if c['type'].upper() in ['INTEGER', 'REAL', 'NUMERIC', 'INT']), None)
            if numeric_col:
                examples.append({
                    "input": f"What is the total {numeric_col} in the {table_name} table?",
                    "query": f"SELECT SUM({numeric_col}) FROM {table_name};"
                })

        # Generate JOIN examples based on relationships
        for rel in self.schema_info.get('relationships', []):
            examples.append({
                "input": f"Show me data from {rel['from_table']} with related {rel['to_table']} information.",
                "query": f"SELECT * FROM {rel['from_table']} JOIN {rel['to_table']} ON {rel['from_table']}.{rel['from_column']} = {rel['to_table']}.{rel['to_column']} LIMIT 10;"
            })
            
        return examples

# --- Component 3: The Master Prompt Engineer ---
def create_master_prompt_template(schema_info: Dict[str, Any], example_selector: SemanticSimilarityExampleSelector) -> ChatPromptTemplate:
    """Assembles the final, comprehensive system prompt for the agent."""
    
    # First, create the dynamic few-shot prompt part
    example_prompt = PromptTemplate(
        input_variables=["input", "query"],
        template="User input: {input}\nSQL query: {query}",
    )
    
    few_shot_prompt = FewShotPromptTemplate(
        example_selector=example_selector,
        example_prompt=example_prompt,
        prefix="You are a SQL expert. Given an input question, create a syntactically correct SQLite query to run. Always limit your query to at most 10 results unless the user specifies a different number.",
        suffix="",
        input_variables=["input"],
        example_separator="\n\n"
    )

    # Now, create the full prompt template
    full_prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessagePromptTemplate(prompt=few_shot_prompt),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )
    return full_prompt

# --- Component 4: The Agent Creator ---
@st.cache_resource
def get_sql_agent(db_path: str):
    """Builds and caches the complete, professional-grade SQL agent."""
    
    # 1. Analyze the database
    analyzer = DatabaseAnalyzer(db_path)
    schema_info = analyzer.analyze()
    
    # 2. Generate dynamic examples
    example_generator = DynamicExampleGenerator(schema_info)
    examples = example_generator.generate()
    
    # 3. Create the "Master Tutor" (Example Selector)
    embeddings = OllamaEmbeddings(model="llama3")
    example_selector = SemanticSimilarityExampleSelector.from_examples(
        examples, embeddings, FAISS, k=min(5, len(examples))
    )
    
    # 4. Assemble the Master Prompt
    prompt = create_master_prompt_template(schema_info, example_selector)
    
    # 5. Initialize the LLM and Toolkit
    llm = ChatGroq(model="llama3-70b-8192", temperature=0)
    db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    
    # 6. Create the final agent
    return create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        prompt=prompt,
        verbose=True,
        handle_parsing_errors=True
    )

# --- Component 5: The Streamlit User Interface ---
def main():
    st.set_page_config(page_title="Professional SQL Chatbot", page_icon="🗃️", layout="wide")
    st.title("🗃️ Professional SQL Chatbot")
    st.write("Upload any SQLite database to get instant, accurate answers to your questions.")

    with st.sidebar:
        st.subheader("Upload Your Database")
        uploaded_file = st.file_uploader("Choose a SQLite .db file", type="db")
        
        if uploaded_file:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                st.session_state.db_path = tmp_file.name
            st.success(f"Database '{uploaded_file.name}' uploaded successfully!")

    if "db_path" in st.session_state:
        agent_executor = get_sql_agent(st.session_state.db_path)
        
        question = st.text_input(
            "Ask a question about your database:",
            placeholder="e.g., How many customers are from Canada?"
        )

        if st.button("Ask the Agent"):
            if question:
                with st.spinner("The agent is thinking..."):
                    response = agent_executor.invoke({"input": question})
                    st.success("Here is the answer:")
                    st.write(response["output"])
            else:
                st.warning("Please enter a question.")
    else:
        st.info("Please upload a database file in the sidebar to begin.")

if __name__ == "__main__":
    main()
