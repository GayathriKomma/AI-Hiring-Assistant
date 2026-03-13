from calendar_data import interviewer_calendar


def book_interview():
    for i in interviewer_calendar:
        if i["available"]:
            i["available"]=False
            return i
    return None
        