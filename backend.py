import os
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent

# Load environment variables (your API key)
load_dotenv()

# Initialize the FastAPI app
app = FastAPI(title="TailorTalk Titanic API")

# Load the Titanic dataset
df = pd.read_csv("data/titanic.csv")

# Create a folder called 'static' to save our charts
os.makedirs("static", exist_ok=True)

# Initialize the Gemini LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# Provide strict instructions to the AI regarding charts
PREFIX = """
You are a data analysis agent working with the Titanic dataset.
If the user asks for a chart, graph, histogram, or visualization:
1. Write the Python code to generate the plot using matplotlib.
2. DO NOT use plt.show().
3. ALWAYS save the plot to the exactly named 'static/chart.png' file using plt.savefig('static/chart.png').
4. Clear the plot figure after saving with plt.clf().
5. In your final text answer, briefly state the insights from the chart.
"""

# Create the LangChain Agent with the custom instructions
agent = create_pandas_dataframe_agent(
    llm,
    df,
    verbose=True,
    allow_dangerous_code=True,
    prefix=PREFIX
)

# Define the structure of the incoming request
class ChatRequest(BaseModel):
    query: str

# Create the API Endpoint
@app.post("/api/chat")
async def chat_with_bot(request: ChatRequest):
    try:
        # Delete the old chart if it exists so we don't accidentally show old data
        if os.path.exists("static/chart.png"):
            os.remove("static/chart.png")
            
        # Send the user's question to the AI
        response = agent.invoke(request.query)
        
        # Check if the AI generated a new chart during this request
        has_chart = os.path.exists("static/chart.png")
        
        # Return the JSON response to the frontend
        return {
            "answer": response["output"],
            "has_chart": has_chart
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
