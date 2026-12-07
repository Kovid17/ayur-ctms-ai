from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from fhir.resources.patient import Patient

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
reply = llm.invoke("Say hello to a student building an Ayurveda AI project!")
print("AI SAYS:", reply.content)

patient = Patient(id="patient-001", active=True, gender="female")
print("FHIR WORKS:", patient.model_dump_json())