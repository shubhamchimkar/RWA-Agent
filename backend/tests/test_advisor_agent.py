import sys
import os

# Ensure we can import the agent from parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from advisor_agent import AdvisorAgent

def test_advisor():
    print("Initializing Advisor Agent...")
    advisor = AdvisorAgent()
    
    test_queries = [
        "Is USDC safe to invest in?",
        "Tell me about Exodus stock.",
        "What is the risk of Tether?"
    ]
    
    for query in test_queries:
        print(f"\n--- Query: {query} ---")
        response = advisor.chat(query)
        print(f"Response: {response}")

if __name__ == "__main__":
    test_advisor()
