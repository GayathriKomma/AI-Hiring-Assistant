from langchain_community.document_loaders import DirectoryLoader , PyPDFLoader,TextLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_chroma import Chroma
from langchain_ollama import  OllamaEmbeddings







def load_documents():
    print("Documents Loading....")
    loader=DirectoryLoader( "data/job_descriptions", glob="*.txt", loader_cls=TextLoader)
    documents=loader.load()
    print("Documents Loaded.....")
    return documents



def split_the_documents():
    documents=load_documents()
    print("Splitting Documents....")

    text_splitter=RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks=text_splitter.split_documents(documents)
    print("Documents Splitted.....")
    return chunks

def create_jd_store():
    print("cerating vector store")
    chunks=split_the_documents()


    embeddings=OllamaEmbeddings(model="nomic-embed-text")

    jd_database=Chroma.from_documents(chunks,embeddings,persist_directory="jd_database")
    jd_database.persist()
    print("Vector store of job descriptions created successfully")
    return jd_database



def get_retriever():
    embeddings=OllamaEmbeddings(model="nomic-embed-text")
    jd_database=Chroma(persist_directory="jd_database",embedding_function=embeddings)

    retriever=jd_database.as_retriever(search_kwargs={"k":3})
    return retriever

# print(get_retriever())


