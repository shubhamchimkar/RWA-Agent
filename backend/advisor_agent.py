from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from analysis_agent import AnalysisAgent
from dotenv import load_dotenv

load_dotenv()

# Initialize Analysis Agent
analysis_agent = AnalysisAgent()

@tool
def analyze_rwa_asset(asset_name: str):
    """
    Analyzes a Real World Asset (RWA) like a stablecoin or stock.
    Returns a score (0-100), risk assessment, and proof-of-reserve status.
    Useful when the user asks about the safety, details, or rating of an asset.
    """
    return analysis_agent.analyze_asset(asset_name)

class AdvisorAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.tools = [analyze_rwa_asset]
        
        system_message = (
            "You are an expert RWA (Real World Asset) Advisor. "
            "You help users analyze stablecoins and tokenized stocks. "
            "Always use the 'analyze_rwa_asset' tool when a user asks about a specific asset. "
            "Base your advice strictly on the tool output (Score, Risk, PoR). "
            "If the risk is High, warn the user. "
            "If the user asks for a recommendation, look for assets with High Score and Low Risk."
        )
        
        self.agent = create_react_agent(self.llm, self.tools, prompt=system_message)

    def chat(self, user_input):
        """
        Process user input and return a response.
        """
        try:
            # LangGraph returns a dictionary with messages
            response = self.agent.invoke({"messages": [("human", user_input)]})
            # Extract the last message content
            return response["messages"][-1].content
        except Exception as e:
            return f"Error processing request: {str(e)}"

if __name__ == "__main__":
    advisor = AdvisorAgent()
    print("Advisor Agent Ready. Type 'quit' to exit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        response = advisor.chat(user_input)
        print(f"Advisor: {response}")
