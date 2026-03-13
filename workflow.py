from resume_processor import ai_hiring_decision, get_resume_text, match_resume_to_jobs,generate_preparation_strategy,improvement_needed
from typing import TypedDict
from langgraph.graph import StateGraph
from book_interview_slot import book_interview
from langgraph.types import Command


class HiringStatus(TypedDict):
    resume_text: str
    matched_jobs: list
    decision: str
    approved: bool
    human_decision: str
    slot: dict
    prep_strategy: str
    improvements: str


def match_jobs_node(state):

    resume = state["resume_text"]

    matched = match_resume_to_jobs(resume)

    return {"matched_jobs": matched}


def ai_decision_node(state):

    resume = state["resume_text"]
    jobs = state["matched_jobs"]

    decision = ai_hiring_decision(resume, jobs)

    print("AI Decision:", decision)

    return {"decision": decision}


def human_approval_node(state):

    decision = state["decision"]

    print("AI Recommendation:", decision)

    human_decision = state.get("human_decision")

    if human_decision == "approve":
        return Command(
            update={"approved": True},
            goto="schedule_interview"
        )

    if human_decision == "reject":
        print("Sorry, you are rejected. But we will help you improve.")

        return Command(
            update={"approved": False},
            goto="improve_areas"
        )

    
    return {}
def schedule_interview_node(state):

        print("Interview scheduling with recruiter.")
        slot=book_interview()
        if slot:
          
            print("Interview Scheduled Successfully!")
            print()
            print("Interviewer:", slot["interviewer"])
            print("Date:", slot["date"])
            print("Time:", slot["time"])
            print("All the Best!!!!")
            print()
            return Command( update={"slot": slot},goto="prepare_for_interview")
        else:
            print("Sorry !! No Slots available")


        return {}


def preparation_for_interview(state):

    print("Generating Interview Preparation Strategy...")

    prep = generate_preparation_strategy(
        state["resume_text"],
        state["decision"]
    )

    print(prep)

    return {"prep_strategy":prep}

def improve_areas_node(state):
    print("Areas to be Improved")
    res=improvement_needed(state["resume_text"],state["decision"])
    print(res)
    return {"improvements":res}


builder = StateGraph(HiringStatus)

builder.add_node("match_jobs", match_jobs_node)
builder.add_node("ai_decision", ai_decision_node)
builder.add_node("human_approval", human_approval_node)
builder.add_node("schedule_interview", schedule_interview_node)
builder.add_node("prepare_for_interview",preparation_for_interview)
builder.add_node("improve_areas",improve_areas_node)

builder.set_entry_point("match_jobs")

builder.add_edge("match_jobs", "ai_decision")
builder.add_edge("ai_decision", "human_approval")


graph = builder.compile()
if __name__ == "__main__":
    resume_text = get_resume_text("data/resumes/Rohit_Kulkarni.pdf")
    graph.invoke({"resume_text": resume_text})

# resume_text = get_resume_text("data/resumes/Pooja_Nair.pdf")

# graph.invoke({
#     "resume_text": resume_text
# })