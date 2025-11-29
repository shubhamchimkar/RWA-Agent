import os
import random
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

class AnalysisAgent:
    def __init__(self, persist_directory="./chroma_db"):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=self.embeddings
        )

    def _parse_content(self, content):
        """
        Parse the page_content string into a dictionary.
        """
        data = {}
        lines = content.split('\n')
        for line in lines:
            if ": " in line:
                key, value = line.split(": ", 1)
                data[key.strip()] = value.strip()
        return data

    def calculate_score(self, asset_data):
        """
        Calculate a 0-100 score based on available data.
        """
        score = 0
        data = self._parse_content(asset_data.get("page_content", ""))
        metadata = asset_data.get("metadata", {})
        
        # Market Cap
        market_cap = data.get("Market Cap", data.get("Total Value", "0"))
        if "$1" in market_cap and "B" in market_cap: # > $1B
            score += 30
        elif "$100" in market_cap and "M" in market_cap: # > $100M
            score += 15
            
        # Stability / Peg (Stablecoins)
        if metadata.get("source_type") == "stablecoin":
            if "US Dollar" in data.get("Pegged Currency", ""):
                score += 30
        
        # Regulation
        regulatory_framework = data.get("License or Regulatory Framework", "")
        if "Regulated" in regulatory_framework or "SEC" in regulatory_framework or "FCA" in regulatory_framework:
            score += 20
            
        # Audit (Stablecoins)
        auditor = data.get("Auditor", "")
        if auditor and "—" not in auditor:
             score += 20
             
        # Transparency (Stocks)
        transparency = data.get("Transparency", "")
        if metadata.get("source_type") == "stock" and transparency and "—" not in transparency:
            score += 20

        return min(score, 100)

    def assess_risk(self, asset_data):
        """
        Assess risk level: Low, Medium, High.
        """
        data = self._parse_content(asset_data.get("page_content", ""))
        metadata = asset_data.get("metadata", {})
        
        risk_level = "Medium"
        reasons = []

        # Regulatory Check
        reg_framework = data.get("License or Regulatory Framework", "")
        if "Non-Regulated" in reg_framework:
            risk_level = "High"
            reasons.append("Asset is non-regulated.")
        
        # Auditor Check (Stablecoins)
        if metadata.get("source_type") == "stablecoin":
            auditor = data.get("Auditor", "")
            if not auditor or "—" in auditor:
                risk_level = "High"
                reasons.append("No auditor listed.")
            elif "Regulated" in reg_framework and auditor and "—" not in auditor:
                risk_level = "Low"
                reasons.append("Regulated and audited.")
                
        # Custodian Check (Stocks)
        if metadata.get("source_type") == "stock":
            custodian = data.get("CustodianLegal Identifier", "") # Based on CSV header
            if not custodian or "—" in custodian:
                 # Keep Medium if regulated, else High?
                 pass
            if "SEC" in reg_framework:
                risk_level = "Low"
                reasons.append("SEC Registered.")

        return {
            "level": risk_level,
            "reasons": reasons
        }

    def check_proof_of_reserve(self, asset_name):
        """
        Mock Proof of Reserve check.
        """
        # Mocking logic: 90% chance of success
        success = random.random() > 0.1
        return {
            "verified": success,
            "last_checked": "2023-10-27T10:00:00Z",
            "provider": "Chainlink (Mock)"
        }

    def analyze_asset(self, asset_name):
        """
        Main analysis function.
        """
        print(f"Searching for {asset_name}...")
        # Retrieve more results to find the best match
        results = self.vectorstore.similarity_search(asset_name, k=5)
        
        if not results:
            return {"error": "Asset not found"}
            
        # Try to find best match
        best_match = None
        best_score = -1 # 0: partial, 1: exact name, 2: exact ticker
        
        for doc in results:
            data = self._parse_content(doc.page_content)
            ticker = data.get("Ticker", "").strip().lower()
            name = data.get("Name", "").strip().lower()
            search_term = asset_name.lower().strip()
            
            # Exact Ticker Match
            if ticker == search_term:
                best_match = doc
                best_score = 2
                print(f"Found exact ticker match: {data.get('Ticker')}")
                break
            
            # Exact Name Match
            if name == search_term:
                if best_score < 1:
                    best_match = doc
                    best_score = 1
                    print(f"Found exact name match: {data.get('Name')}")
            
            # Partial Name Match (if no better match found yet)
            if search_term in name:
                if best_score < 0:
                    best_match = doc
                    best_score = 0
                    print(f"Found partial name match: {data.get('Name')}")
        
        selected_doc = best_match if best_match else results[0]
        selected_data = self._parse_content(selected_doc.page_content)
        
        if not best_match:
             print(f"No exact match found. Using top result: {selected_data.get('Ticker')}")

        asset_info = {
            "page_content": selected_doc.page_content,
            "metadata": selected_doc.metadata
        }
        
        score = self.calculate_score(asset_info)
        risk = self.assess_risk(asset_info)
        por = self.check_proof_of_reserve(asset_name)
        
        return {
            "asset_name": selected_data.get("Name", asset_name), # Use actual name from doc
            "ticker": selected_data.get("Ticker"),
            "score": score,
            "risk": risk,
            "proof_of_reserve": por,
            "details": selected_doc.page_content, # Return full content for debug
            "metadata": selected_doc.metadata
        }

if __name__ == "__main__":
    agent = AnalysisAgent()
    result = agent.analyze_asset("USDC")
    print(result)
