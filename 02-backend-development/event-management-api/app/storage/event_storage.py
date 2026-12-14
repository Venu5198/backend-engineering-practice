
events_db = []


def save_event(event: dict):
    events_db.append(event)
    return event


def get_all_events():
    return events_db


def get_event_by_id(event_id: str):
    for event in events_db:
        if event["event_id"] == event_id:
            return event
    return None


def update_event(event_id: str, update_data: dict):
    event = get_event_by_id(event_id)

    if event is None:
        return None

    event.update(update_data)
    return event


def delete_event(event_id: str):
    event = get_event_by_id(event_id)

    if event is None:
        return False

    events_db.remove(event)
    return True
