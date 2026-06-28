# 1. IMPORTS
# ==========================================
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from ddgs import DDGS

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================
load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

if API_KEY is None:
    raise ValueError("GOOGLE_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

# ==========================================
# 2. DEFINE TOOLS (From Step 3)
# ==========================================
from ddgs import DDGS

def web_search(query: str) -> str:
    print(f"🔍 [Tool Executing] Searching: {query}")

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            return "No results found."

        output = []

        for i, result in enumerate(results, 1):
            output.append(
                f"{i}. {result.get('title','')}\n"
                f"{result.get('body','')}\n"
                f"{result.get('href','')}\n"
            )

        return "\n".join(output)

    except Exception as e:
        return f"Search Error: {e}"
# ==========================================
# 3. SYSTEM PROMPT (From Step 4)
# ==========================================
SYSTEM_PROMPT = """
You are a smart AI Agent equipped with a web search tool.
Your goal is to answer the user's question accurately.

You have access to the following tool:
- web_search(query): Use this to search the internet for current events, facts, or real-time info.
You have access to the following tools:

1. web_search(query)
   - Search the internet for current information.

2. calculator(expression)
   - Solve mathematical expressions.

Rules:

- Use calculator for arithmetic.
- Use web_search for facts and recent information.
CRITICAL RULES:
1. If you need to look up information, you MUST use the tool. 
2. When you decide to use a tool, respond EXACTLY in this format:
   Thought: [Reason why you need the tool]
   Action: web_search([your search query here])
   
3. Once you get the tool output (Observation), you will analyze it. If you have the final answer, respond in this format:
   Thought: [I now have the answer]
   Final Answer: [Your complete, well-formulated answer to the user]

Do not invent tool names. Only use 'web_search'.
"""

# ==========================================
# 4. RE-ACT CORE LOOP LOGIC (From Step 5)
# ==========================================

def run_agent(user_question: str):
    print(f"🚀 User Asked: {user_question}\n" + "-"*40)
    
    messages = [
        types.Content(role="user", parts=[types.Part.from_text(text=SYSTEM_PROMPT + f"\nUser Question: {user_question}")])
    ]
    
    max_iterations = 5
    
    for iteration in range(max_iterations):
        response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages
        )
        
        assistant_text = response.text
        print(assistant_text) 
        
        messages.append(types.Content(role="model", parts=[types.Part.from_text(text=assistant_text)]))
        
        if "Action: web_search(" in assistant_text:
            start = assistant_text.find("Action: web_search(") + len("Action: web_search(")
            end = assistant_text.find(")", start)
            search_query = assistant_text[start:end].strip("'\"")
            
            observation = web_search(search_query)
            print("\n========== OBSERVATION ==========")
            print(observation)
            print("================================\n")
            
            messages.append(types.Content(
                role="user", 
                parts=[types.Part.from_text(text=f"Observation: {observation}")]
            ))
        elif "Action: calculator(" in assistant_text:
            start = assistant_text.find("Action: calculator(") + len("Action: calculator(")
            end = assistant_text.find(")", start)

            expression = assistant_text[start:end]

            observation = calculator(expression)

            messages.append(
            types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=f"Observation: {observation}"
                )
            ]
        )
    )   
        elif "Final Answer:" in assistant_text:
            answer = assistant_text.split("Final Answer:")[1].strip()

            print("\n✅ Task Completed successfully!")

        return answer
    else:
        print("\n❌ Agent stopped: Reached maximum iterations.")
def calculator(expression: str):
    try:
        return str(eval(expression))
    except Exception as e:
        return str(e)
# ==========================================
# 5. EXECUTION / TESTING (From Step 6)
# ==========================================
if __name__ == "__main__":
    question = input("Ask me anything: ")
    run_agent(question)