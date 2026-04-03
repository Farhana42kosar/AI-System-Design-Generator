from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.memory import ConversationBufferMemory
from langchain_core.runnables import RunnableParallel
from vector_store import retrieve_context
import os
from vector_store import retrieve_context, add_to_vector_db
from dotenv import load_dotenv
import json
from functools import lru_cache

load_dotenv()

#  Toggle
USE_FAKE_LLM = os.getenv("USE_FAKE_LLM", "true").lower() == "true"

#  Memory 
memory = ConversationBufferMemory(return_messages=True)

#  LIMIT HISTORY (token optimization)
MAX_HISTORY = 3


#  FAKE LLM 

def fake_llm_response(step):
    data = {
        "requirements": {
            "requirements": {
                "functional": ["Login", "Booking", "Payment"],
                "non_functional": ["Scalable", "Secure"]
            }
        },
        "architecture": {
            "architecture": {
                "type": "microservices",
                "services": ["user-service", "booking-service"]
            }
        },
        "tech_stack": {
            "tech_stack": {
                "backend": ["FastAPI"],
                "frontend": ["React"],
                "database": "MongoDB",
                "tools": ["Docker"]
            }
        },
        "database": {
            "database": {
                "type": "NoSQL",
                "tables": ["users", "bookings"]
            }
        },
        "apis": {
            "apis": ["GET /users", "POST /book"]
        },
        "scaling": {
            "scaling": ["horizontal scaling", "load balancing"]
        }
    }
    return data[step]


#  REAL LLM

def get_llm():
    return ChatOpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        model="openrouter/auto",
        max_tokens=200
    )


#  SAFE CALL 

def safe_invoke(chain, inputs):
    try:
        return chain.invoke(inputs).content
    except:
        return "{}"


#  CLEAN JSON (fallback)

def clean_json(result):
    if isinstance(result, dict):
        return result

    cleaned = result.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(cleaned)
    except:
        return {"error": "Invalid JSON", "raw": cleaned}


#  REQUIREMENTS

@lru_cache(maxsize=50)
def get_requirements(system):

    if USE_FAKE_LLM:
        return fake_llm_response("requirements")

    schemas = [
        ResponseSchema(name="functional", description="functional requirements"),
        ResponseSchema(name="non_functional", description="non functional requirements"),
    ]

    parser = StructuredOutputParser.from_response_schemas(schemas)
    format_instructions = parser.get_format_instructions()

    prompt = PromptTemplate.from_template("""
Generate system requirements.

System: {system}

{format_instructions}
""")

    chain = prompt | get_llm()

    result = safe_invoke(chain, {
        "system": system,
        "format_instructions": format_instructions
    })

    return {"requirements": parser.parse(result)}


#  ARCHITECTURE

def get_architecture(requirements):

    if USE_FAKE_LLM:
        return fake_llm_response("architecture")

    prompt = PromptTemplate.from_template("""
Generate system architecture in JSON.

Requirements:
{requirements}

Format:
{{
  "architecture": {{
    "type": "",
    "services": []
  }}
}}
""")

    chain = prompt | get_llm()
    result = safe_invoke(chain, {"requirements": json.dumps(requirements)})

    return clean_json(result)


#  PARALLEL STEP 
def parallel_steps(arch):

    if USE_FAKE_LLM:
        return {
            "tech": fake_llm_response("tech_stack"),
            "db": fake_llm_response("database"),
            "apis": fake_llm_response("apis"),
            "scaling": fake_llm_response("scaling"),
        }

    parallel = RunnableParallel({
        "tech": lambda x: get_tech_stack(x["architecture"]),
        "db": lambda x: get_database(x["architecture"]),
        "apis": lambda x: get_apis(x["architecture"]),
        "scaling": lambda x: get_scaling(x["architecture"]),
    })

    return parallel.invoke({
        "architecture": arch["architecture"]
    })


#  TECH STACK

def get_tech_stack(architecture):

    prompt = PromptTemplate.from_template("""
Suggest tech stack.

Architecture:
{architecture}

Format:
{{
  "tech_stack": {{
    "backend": [],
    "frontend": [],
    "database": "",
    "tools": []
  }}
}}
""")

    chain = prompt | get_llm()
    result = safe_invoke(chain, {"architecture": json.dumps(architecture)})

    return clean_json(result)


#  DATABASE

def get_database(architecture):

    prompt = PromptTemplate.from_template("""
Design database.

Architecture:
{architecture}

Format:
{{
  "database": {{
    "type": "",
    "tables": []
  }}
}}
""")

    chain = prompt | get_llm()
    result = safe_invoke(chain, {"architecture": json.dumps(architecture)})

    return clean_json(result)


#  APIs

def get_apis(architecture):

    prompt = PromptTemplate.from_template("""
Generate APIs.

Architecture:
{architecture}

Format:
{{
  "apis": []
}}
""")

    chain = prompt | get_llm()
    result = safe_invoke(chain, {"architecture": json.dumps(architecture)})

    return clean_json(result)


# =========================
#  SCALING
# =========================
def get_scaling(architecture):

    prompt = PromptTemplate.from_template("""
Generate scaling strategy.

Architecture:
{architecture}

Format:
{{
  "scaling": []
}}
""")

    chain = prompt | get_llm()
    result = safe_invoke(chain, {"architecture": json.dumps(architecture)})

    return clean_json(result)


#  FINAL CHAIN

def run_chain(user_input):

    #  LOAD MEMORY (LIMITED)

    history = memory.load_memory_variables({})
    recent_history = str(history.get("history", ""))[-500:]  # limit tokens
    retrieved_context = retrieve_context(user_input)
    print("reterived text")
    print(retrieved_context)

    full_input = f"""
Relevant Knowledge:
{retrieved_context}

Chat History:
{recent_history}

User Request:
{user_input}
"""

    #  STEP 1
    req = get_requirements(full_input)

    #  STEP 2
    arch = get_architecture(req)

    #  STEP 3 (PARALLEL )
    parallel_result = parallel_steps(arch)

    final_output = {
        **req,
        **arch,
        **parallel_result.get("tech", {}),
        **parallel_result.get("db", {}),
        **parallel_result.get("apis", {}),
        **parallel_result.get("scaling", {}),
    }
    #  SAVE GENERATED OUTPUT
    if len(str(final_output))>50:

       add_to_vector_db(str(final_output))

    #  SAVE MEMORY
    memory.save_context(
        {"input": user_input},
        {"output": str(final_output)}
    )

    return final_output