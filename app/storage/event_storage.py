events_db = []


def save_event(event: dict):

    events_db.append(event)

    return event


def get_all_events():

    return events_db