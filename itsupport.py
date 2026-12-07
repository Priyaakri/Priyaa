import json
import os
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="IT Support & Complaint Ticket System",
    page_icon="🎫",
    layout="wide",
)


DATA_DIR = "data"
TICKETS_FILE = os.path.join(DATA_DIR, "tickets.json")
HISTORY_FILE = os.path.join(DATA_DIR, "ticket_history.json")

CATEGORIES = ["Technical", "Payment", "Account", "Website", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
STAFF_MEMBERS = ["Unassigned", "Aarav Mehta", "Neha Verma", "Rohan Kulkarni", "Kavita Nair"]


def init_storage():
    """Ensure data directory and JSON files exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(TICKETS_FILE):
        with open(TICKETS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)


def load_tickets() -> list[dict]:
    with open(TICKETS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def save_tickets(tickets: list[dict]):
    with open(TICKETS_FILE, "w", encoding="utf-8") as f:
        json.dump(tickets, f, indent=2)


def load_history() -> list[dict]:
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def save_history(history: list[dict]):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def append_history(ticket_id: str, action: str, old_value: str, new_value: str, note: str):
    history = load_history()
    history.append(
        {
            "ticket_id": ticket_id,
            "changed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "old_value": old_value,
            "new_value": new_value,
            "note": note.strip(),
        }
    )
    save_history(history)


def generate_ticket_id(tickets: list[dict]) -> str:
    """Generate a unique ticket ID like TCK-1001."""
    existing_nums = []
    for t in tickets:
        t_id = str(t.get("ticket_id", ""))
        parts = t_id.split("-")
        if len(parts) == 2 and parts[1].isdigit():
            existing_nums.append(int(parts[1]))
    next_num = max(existing_nums, default=1000) + 1
    return f"TCK-{next_num}"


init_storage()


st.sidebar.title("🎫 Helpdesk Portal")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Create Ticket", "Manage Tickets", "Track Ticket"],
)

st.title("IT Support & Complaint Ticket Management System")


if page == "Dashboard":
    st.header("Ticket Dashboard")
    tickets = load_tickets()

    total_tickets = len(tickets)
    open_tickets = sum(1 for t in tickets if t.get("status") == "Open")
    in_progress_tickets = sum(1 for t in tickets if t.get("status") == "In Progress")
    resolved_tickets = sum(1 for t in tickets if t.get("status") == "Resolved")
    closed_tickets = sum(1 for t in tickets if t.get("status") == "Closed")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Tickets", total_tickets)
    c2.metric("Open", open_tickets)
    c3.metric("In Progress", in_progress_tickets)
    c4.metric("Resolved", resolved_tickets)
    c5.metric("Closed", closed_tickets)

    st.divider()
    st.subheader("Recent Tickets")
    if tickets:
        df = pd.DataFrame(tickets)
        display_cols = [
            col
            for col in [
                "ticket_id",
                "title",
                "customer_name",
                "category",
                "priority",
                "assigned_to",
                "status",
                "created_at",
            ]
            if col in df.columns
        ]
        st.dataframe(
            df[display_cols].sort_values(by="created_at", ascending=False),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No tickets created yet. Go to *Create Ticket* to submit a support request.")


elif page == "Create Ticket":
    st.header("Submit a Support / Complaint Ticket")

    with st.form("create_ticket_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        customer_name = col1.text_input("Customer Name *", placeholder="e.g., Priya Nair").strip()
        customer_email = col2.text_input("Customer Email *", placeholder="e.g., priya@example.com").strip()

        title = st.text_input("Issue Title *", placeholder="e.g., Unable to complete payment").strip()
        category = st.selectbox("Category *", CATEGORIES)
        description = st.text_area(
            "Detailed Description *",
            placeholder="Describe the issue clearly with any error messages or steps...",
            height=120,
        ).strip()

        submitted = st.form_submit_button("Submit Ticket", type="primary")

        if submitted:
            if not customer_name or not customer_email or not title or not description:
                st.error("Please fill in all required fields marked with *.")
            elif "@" not in customer_email or "." not in customer_email.split("@")[-1]:
                st.error("Please enter a valid email address.")
            else:
                tickets = load_tickets()
                new_id = generate_ticket_id(tickets)
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                new_ticket = {
                    "ticket_id": new_id,
                    "customer_name": customer_name,
                    "customer_email": customer_email,
                    "title": title,
                    "description": description,
                    "category": category,
                    "priority": "Medium",       # Default priority until staff updates it
                    "assigned_to": "Unassigned",
                    "status": "Open",
                    "created_at": now_str,
                    "updated_at": now_str,
                }
                tickets.append(new_ticket)
                save_tickets(tickets)

                append_history(
                    ticket_id=new_id,
                    action="Ticket Created",
                    old_value="-",
                    new_value="Open",
                    note=f"Submitted by {customer_name} ({customer_email})",
                )

                st.success(f" Ticket submitted successfully! Your Ticket ID is *{new_id}*.")
                st.info(f"Save *{new_id}* to track your ticket status anytime in the *Track Ticket* tab.")


elif page == "Manage Tickets":
    st.header("Manage Tickets (Support Staff)")
    tickets = load_tickets()
    history = load_history()

    if not tickets:
        st.info("No tickets available to manage.")
    else:
        
        st.subheader("Search & Filter Tickets")
        f1, f2, f3, f4 = st.columns(4)
        search_query = f1.text_input("Search by Ticket ID or Email").strip().lower()
        status_filter = f2.selectbox("Status", ["All"] + STATUSES)
        category_filter = f3.selectbox("Category", ["All"] + CATEGORIES)
        priority_filter = f4.selectbox("Priority", ["All"] + PRIORITIES)

        filtered_tickets = []
        for t in tickets:
            matches_search = (
                not search_query
                or search_query in str(t.get("ticket_id", "")).lower()
                or search_query in str(t.get("customer_email", "")).lower()
            )
            matches_status = status_filter == "All" or t.get("status") == status_filter
            matches_category = category_filter == "All" or t.get("category") == category_filter
            matches_priority = priority_filter == "All" or t.get("priority") == priority_filter

            if matches_search and matches_status and matches_category and matches_priority:
                filtered_tickets.append(t)

        st.markdown(f"*Showing {len(filtered_tickets)} of {len(tickets)} ticket(s)*")
        if filtered_tickets:
            df_filtered = pd.DataFrame(filtered_tickets)
            cols = [
                c
                for c in [
                    "ticket_id",
                    "title",
                    "customer_name",
                    "customer_email",
                    "category",
                    "priority",
                    "assigned_to",
                    "status",
                    "updated_at",
                ]
                if c in df_filtered.columns
            ]
            st.dataframe(df_filtered[cols], use_container_width=True, hide_index=True)
        else:
            st.warning("No tickets match the selected search or filter criteria.")

        st.divider()

        
        st.subheader("Open & Update Ticket")
        ticket_choices = {
            f"{t['ticket_id']} — {t['title']} [{t['priority']} | {t['status']}]": t["ticket_id"]
            for t in tickets
        }
        selected_label = st.selectbox("Select a Ticket to Open", list(ticket_choices.keys()))
        selected_id = ticket_choices[selected_label]

        t_idx = next(i for i, t in enumerate(tickets) if t["ticket_id"] == selected_id)
        ticket = tickets[t_idx]

        with st.container(border=True):
            st.markdown(f"### {ticket['ticket_id']}: {ticket['title']}")
            st.markdown(
                f"*Customer:* {ticket['customer_name']} ({ticket['customer_email']}) | "
                f"*Category:* {ticket['category']} | "
                f"*Created:* {ticket['created_at']}"
            )
            st.write("*Description:*")
            st.write(ticket["description"])

            with st.form("update_ticket_form"):
                u1, u2, u3 = st.columns(3)

                curr_priority = ticket.get("priority", "Medium")
                p_index = PRIORITIES.index(curr_priority) if curr_priority in PRIORITIES else 1
                new_priority = u1.selectbox("Priority", PRIORITIES, index=p_index)

                curr_staff = ticket.get("assigned_to", "Unassigned")
                s_index = STAFF_MEMBERS.index(curr_staff) if curr_staff in STAFF_MEMBERS else 0
                new_staff = u2.selectbox("Assign To", STAFF_MEMBERS, index=s_index)

                curr_status = ticket.get("status", "Open")
                st_index = STATUSES.index(curr_status) if curr_status in STATUSES else 0
                new_status = u3.selectbox("Status", STATUSES, index=st_index)

                update_note = st.text_input(
                    "Update Note *",
                    placeholder="e.g., Investigated logs, assigned to backend team",
                ).strip()

                save_btn = st.form_submit_button("Save Ticket Update", type="primary")

                if save_btn:
                    changed_fields = []
                    if new_priority != curr_priority:
                        changed_fields.append(("Priority Updated", curr_priority, new_priority))
                    if new_staff != curr_staff:
                        changed_fields.append(("Assigned Staff Updated", curr_staff, new_staff))
                    if new_status != curr_status:
                        changed_fields.append(("Status Updated", curr_status, new_status))

                    if not changed_fields and not update_note:
                        st.warning("No changes detected and no update note entered.")
                    elif not update_note:
                        st.error("Please enter a short update note before saving.")
                    else:
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        tickets[t_idx]["priority"] = new_priority
                        tickets[t_idx]["assigned_to"] = new_staff
                        tickets[t_idx]["status"] = new_status
                        tickets[t_idx]["updated_at"] = now_str
                        save_tickets(tickets)

                        if changed_fields:
                            for action_name, old_v, new_v in changed_fields:
                                append_history(
                                    ticket_id=selected_id,
                                    action=action_name,
                                    old_value=str(old_v),
                                    new_value=str(new_v),
                                    note=update_note,
                                )
                        else:
                            append_history(
                                ticket_id=selected_id,
                                action="Update Note Added",
                                old_value=curr_status,
                                new_value=new_status,
                                note=update_note,
                            )

                        st.success(f"Ticket *{selected_id}* updated successfully!")
                        st.rerun()

        
        st.subheader("Ticket Update History")
        ticket_logs = [h for h in load_history() if h.get("ticket_id") == selected_id]
        if ticket_logs:
            hist_df = pd.DataFrame(ticket_logs)
            st.dataframe(
                hist_df[["changed_at", "action", "old_value", "new_value", "note"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No update history recorded for this ticket yet.")


elif page == "Track Ticket":
    st.header("Track Your Ticket")
    st.caption("Enter your Ticket ID to view only your ticket's current status, priority, and latest update.")

    lookup_id = st.text_input("Enter Ticket ID", placeholder="e.g., TCK-1001").strip().upper()

    if lookup_id:
        tickets = load_tickets()
        history = load_history()

        matched_ticket = next(
            (t for t in tickets if str(t.get("ticket_id", "")).upper() == lookup_id),
            None,
        )

        if not matched_ticket:
            st.error(f"No ticket found with ID *{lookup_id}*. Please check the ID and try again.")
        else:
            ticket_updates = [
                h for h in history if str(h.get("ticket_id", "")).upper() == lookup_id
            ]
            latest_update = ticket_updates[-1] if ticket_updates else None

            st.success(f"Ticket *{matched_ticket['ticket_id']}* found.")
            with st.container(border=True):
                st.markdown(f"### {matched_ticket['title']}")
                m1, m2, m3 = st.columns(3)
                m1.metric("Current Status", matched_ticket.get("status", "Open"))
                m2.metric("Priority", matched_ticket.get("priority", "Medium"))
                m3.metric("Last Updated", matched_ticket.get("updated_at", "-"))

                st.divider()
                st.markdown("*Latest Update:*")
                if latest_update:
                    st.write(
                        f"- *Date & Time:* {latest_update['changed_at']}\n"
                        f"- *Action:* {latest_update['action']} ({latest_update['old_value']} → {latest_update['new_value']})\n"
                        f"- *Note:* {latest_update['note']}"
                    )
                else:
                    st.write("No updates posted yet.")