import streamlit as st
import tempfile

# ===============================
# Load Workflow (cached)
# ===============================

@st.cache_resource
def load_workflow():
    from workflow import graph
    from resume_processor import get_resume_text
    return graph, get_resume_text


graph, get_resume_text = load_workflow()

st.title("AI Hiring Assistant")
st.write("Upload a resume and evaluate the candidate using the AI hiring workflow.")

uploaded_file = st.file_uploader("Upload Resume", type=["pdf"])


# ===============================
# Initialize session state
# ===============================

if "result" not in st.session_state:
    st.session_state.result = None

if "resume_text" not in st.session_state:
    st.session_state.resume_text = None

if "human_decision" not in st.session_state:
    st.session_state.human_decision = None


# ===============================
# Resume Upload Section
# ===============================

if uploaded_file is not None:

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(uploaded_file.read())
        temp_path = temp_file.name

    st.success("Resume uploaded successfully!")

    if st.button("Evaluate Candidate"):

        with st.spinner("Running AI Hiring Workflow..."):

            resume_text = get_resume_text(temp_path)
            st.session_state.resume_text = resume_text

            result = graph.invoke({
                "resume_text": resume_text
            })

            st.session_state.result = result

        st.success("AI Evaluation Completed!")


# ===============================
# Display AI Decision
# ===============================

if st.session_state.result:

    result = st.session_state.result

    st.divider()

    st.subheader("AI Decision")

    if result.get("decision"):
        st.write(result["decision"])

    if result.get("score"):
        st.metric("Match Score", f"{result['score']}%")

    if result.get("reason"):
        st.markdown("### Reason")
        st.write(result["reason"])


    # ===============================
    # Recruiter Decision
    # ===============================

    st.write("### Recruiter Decision")

    col1, col2 = st.columns(2)

    if col1.button("Approve Candidate"):
        st.session_state.human_decision = "approve"

    if col2.button("Reject Candidate"):
        st.session_state.human_decision = "reject"


# ===============================
# Continue Workflow After Decision
# ===============================

if st.session_state.human_decision:

    with st.spinner("Processing recruiter decision..."):

        result = graph.invoke({
            "resume_text": st.session_state.resume_text,
            "decision": st.session_state.result.get("decision"),
            "human_decision": st.session_state.human_decision
        })

        st.session_state.result = result
        st.session_state.human_decision = None

    st.success("Decision processed successfully!")


    # ===============================
    # Approved Flow
    # ===============================

    slot = result.get("slot")

    if slot:

        st.subheader("Interview Scheduled")

        st.success("Interview slot confirmed!")

        st.write("**Interviewer:**", slot.get("interviewer"))
        st.write("**Date:**", slot.get("date"))
        st.write("**Time:**", slot.get("time"))


    # ===============================
    # Preparation Strategy
    # ===============================

    prep = result.get("prep_strategy")

    if prep:

        st.subheader("Interview Preparation Strategy")

        with st.expander("View Preparation Plan"):
            st.markdown(prep)


    # ===============================
    # Rejected Flow
    # ===============================

    improvements = result.get("improvements")

    if improvements:

        st.error("Candidate Rejected")

        st.subheader("Areas to Improve")

        st.markdown(improvements)