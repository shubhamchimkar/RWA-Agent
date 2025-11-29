import sys
import os

# Ensure we can import the agent from parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis_agent import AnalysisAgent

def test_agent():
    print("Initializing Analysis Agent...")
    agent = AnalysisAgent()
    
    test_assets = ["USDC", "Tether", "Exodus"]
    
    for asset in test_assets:
        print(f"\n--- Analyzing {asset} ---")
        result = agent.analyze_asset(asset)
        
        print(f"Score: {result.get('score')}")
        print(f"Risk: {result.get('risk')}")
        print(f"PoR: {result.get('proof_of_reserve')}")
        
        if "error" in result:
            print(f"Error: {result['error']}")

if __name__ == "__main__":
    test_agent()
