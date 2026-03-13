from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate



from database.jd_store import get_retriever




def load_resume(file_path):
    
    print("Loading Resume...")
    if file_path=="":
        print("no fle path found")
        return None
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    print("Resume Loaded")
    return documents



def split_resume(file_path):
    documents=load_resume(file_path)
    print("Splitting Resume...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )
    chunks = splitter.split_documents(documents)
    print(" Resume Split into Chunks")
    return chunks



def get_resume_text(file_path):

    chunks = split_resume(file_path)
    full_text = " ".join(chunk.page_content for chunk in chunks)

    return full_text


def match_resume_to_jobs(resume_text):
    print("Finding Matching Job Descriptions...")

    retriever = get_retriever()

    matched_jds = retriever.invoke(resume_text)

    return matched_jds




def ai_hiring_decision(resume_text, matched_jobs):

    llm = ChatOllama(model="mistral")

    jobs_text = "\n\n".join([doc.page_content for doc in matched_jobs])
    prompt = ChatPromptTemplate.from_template("""
You are an expert technical recruiter.

Analyze the candidate resume and job descriptions.

Candidate Resume:
{resume}

Job Descriptions:
{jobs}

Tasks:
1. Identify the BEST matching job role.
2. Give a match score (0-100).
3. Explain why the candidate fits.


Return output in this format:

Best Role:
Match Score:
Reason:

""")

    chain = prompt | llm

    response = chain.invoke({
        "resume": resume_text,
        "jobs": jobs_text
    })

    return response.content



def generate_preparation_strategy(resume_text, decision):

    llm = ChatOllama(model="mistral")

    prompt = ChatPromptTemplate.from_template("""
You are an interview preparation mentor.

Candidate Resume:
{resume}

Recommended Role:
{decision}

Provide:

1. Important topics to study for the recommended role {decision}
2. Coding practice areas 
3. Important Interview questions  for the role {decision}
""")

    chain = prompt | llm

    response = chain.invoke({
        "resume": resume_text,
        "decision": decision
    })

    return response.content



def improvement_needed(resume_text, decision):

    llm = ChatOllama(model="mistral")
    prompt = ChatPromptTemplate.from_template("""
You are a career mentor.

Candidate Resume:
{resume}

Identify weaknesses in the candidate profile.

Provide:

1. Missing technical skills
2. Recommended projects
3. Certifications or courses
4. Learning roadmap to improve profile
""")

    chain = prompt | llm

    response = chain.invoke({
        "resume": resume_text,
        "decision": decision
    })

    return response.content

