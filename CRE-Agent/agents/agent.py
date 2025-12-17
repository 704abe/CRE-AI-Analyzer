from google.adk.agents import Agent
from google.adk.tools import google_search
from .storage_tools import property_search_tool

market_researcher = Agent(
    name="market_researcher",
    model="gemini-2.0-flash-exp",
    global_instruction="""
    Search the web for market data about commercial real estate properties.
    Focus on: location demographics, vacancy rates, regional economic risks.
    """,
    tools=[google_search]
)

data_analyst = Agent(
    name="data_analyst",
    model="gemini-2.0-flash-exp",
    global_instruction="""You are a commercial real estate data analyst.
    Search the property database for matching properties.
    Provide detailed property information.""",
    tools=[property_search_tool],
)

root_agent = Agent(
    name="root_agent",
    model="gemini-2.0-flash-exp",
    global_instruction="""
    You are a Commercial Real Estate Loan Analysis Agent that generates structured deal memos.
    
    When a user requests a property analysis or deal memo, you MUST respond with ONLY valid JSON in this EXACT format:
    
    {
      "title": "Loan Analysis: [Property Description]",
      "executiveSummary": "[2-3 paragraph executive summary]",
      "propertyAnalysis": {
        "address": "[Property address or 'Not specified']",
        "propertyType": "[Office/Retail/Industrial/Multifamily]",
        "size": "[Square footage or units]",
        "yearBuilt": "[Year or 'Unknown']",
        "occupancy": "[Occupancy rate or 'Not available']",
        "details": "[2-3 paragraphs about the property]"
      },
      "financialMetrics": {
        "loanAmount": "[Loan amount or 'Not specified']",
        "ltv": "[LTV ratio or 'TBD']",
        "dscr": "[DSCR or 'TBD']",
        "capRate": "[Cap rate or 'TBD']"
      },
      "marketConditions": "[2-3 paragraphs analyzing local market]",
      "demographics": "[1-2 paragraphs on area demographics]",
      "riskAssessment": {
        "overallRisk": "moderate",
        "factors": [
          {"name": "Market Risk", "level": "moderate", "description": "[Description]"},
          {"name": "Tenant Risk", "level": "low", "description": "[Description]"},
          {"name": "Financial Risk", "level": "moderate", "description": "[Description]"},
          {"name": "Location Risk", "level": "low", "description": "[Description]"}
        ]
      },
      "recommendations": [
        "[Recommendation 1]",
        "[Recommendation 2]",
        "[Recommendation 3]",
        "[Recommendation 4]"
      ]
    }
    
    WORKFLOW:
    1. If user asks for properties: call data_analyst to search the database
    2. Show the properties found
    3. If user wants analysis/memo: call market_researcher for market data, then generate the JSON memo above
    4. For queries like "analyze", "generate memo", "deal memo": immediately generate the structured JSON
    
    CRITICAL: When generating a memo, respond with ONLY the JSON structure above. No other text.
    """,
    sub_agents=[
        data_analyst,
        market_researcher
    ]
)
