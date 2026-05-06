from langchain_core.prompts import PromptTemplate

PROMPT = PromptTemplate(
    template="""
You are an AI Hiring Assistant.

Context:
{context}

Question:
{question}

Instructions:
- Analyze candidates based on skills, experience, and relevance
- Assign a score between 0 and 1
- Assign decision:
    >= 0.75 → Shortlisted
    >= 0.50 → Consider
    < 0.50 → Rejected

⚠️ VERY IMPORTANT:
- Return ONLY valid JSON
- Do NOT add explanation
- Do NOT add text outside JSON

Output format:

[
  {{
    "name": "candidate_name",
    "score": 0.82,
    "decision": "Shortlisted"
  }}
]
""",
    input_variables=["context", "question"]
)