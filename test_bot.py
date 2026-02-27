import os
import pandas as pd
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent

# Load the API key from your hidden .env file
load_dotenv()

# 1. Load the Titanic dataset into a Pandas DataFrame
df = pd.read_csv("data/titanic.csv")

# 2. Initialize the Gemini AI model
# We set temperature to 0 so the AI gives factual, analytical answers rather than creative ones
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# 3. Create the LangChain Agent
# This agent acts as a bridge between Gemini and your Pandas DataFrame
agent = create_pandas_dataframe_agent(
    llm,
    df,
    verbose=True, # This prints the AI's step-by-step thinking process to the terminal
    allow_dangerous_code=True # Required by LangChain so the AI can execute Python code to analyze the data
)

# 4. Ask the test question
question = "What percentage of passengers were male on the Titanic?"
print(f"\n--- Asking the AI: '{question}' ---\n")

# Run the agent
response = agent.invoke(question)

print("\n=== FINAL ANSWER ===")
print(response["output"])
