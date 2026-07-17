"""LangGraph tools for HCP interaction management.

5 tools that the LLM agent can call:
1. log_interaction     — Parse free-text and populate empty fields
2. edit_interaction    — Modify only explicitly referenced fields
3. add_material_or_sample — Append to materials/samples lists
4. suggest_followups   — Generate AI follow-up suggestions
5. schedule_followup   — Commit an accepted follow-up to DB
"""

import json
from datetime import datetime, date, timedelta
from typing import Optional
from langchain_core.tools import tool


@tool
def log_interaction(
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    date_str: Optional[str] = None,
    time_str: Optional[str] = None,
    attendees: Optional[list[str]] = None,
    topics_discussed: Optional[str] = None,
    materials_shared: Optional[list[str]] = None,
    samples_distributed: Optional[list[dict]] = None,
    sentiment: Optional[str] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[list[str]] = None,
) -> str:
    """Log a new HCP interaction by populating form fields from a free-text description.

    Use this tool when the user describes a NEW interaction they had with a healthcare
    professional. Extract all available information from their message and populate
    the corresponding fields.

    Only fill fields that are explicitly mentioned or can be confidently inferred.
    Leave unmentioned fields as None/empty — do NOT guess or fabricate data.

    For date_str: use ISO format YYYY-MM-DD. If the user says "today", use today's date.
    If they say "yesterday", use yesterday's date. Relative dates should be resolved.

    For time_str: use HH:MM format (24-hour). Only set if explicitly mentioned.

    For sentiment: must be exactly one of "Positive", "Neutral", or "Negative".

    For samples_distributed: use list of dicts with "name" and "quantity" keys.
    Example: [{"name": "CardioFlow 10mg", "quantity": 2}]

    Args:
        hcp_name: Name of the healthcare professional (e.g., "Dr. Sarah Chen")
        interaction_type: Type of interaction — "Meeting", "Call", "Email", "Video Call", "Conference"
        date_str: Date of the interaction in YYYY-MM-DD format
        time_str: Time of the interaction in HH:MM format
        attendees: List of other attendees present
        topics_discussed: Summary of topics discussed
        materials_shared: List of materials/documents shared
        samples_distributed: List of samples given, each with name and quantity
        sentiment: Overall sentiment — "Positive", "Neutral", or "Negative"
        outcomes: Key outcomes or decisions made
        follow_up_actions: List of follow-up actions identified

    Returns:
        JSON string with the fields that were populated (the "patch").
    """
    patch = {}
    if hcp_name:
        patch["hcpName"] = hcp_name
    if interaction_type:
        patch["interactionType"] = interaction_type
    if date_str:
        patch["date"] = date_str
    if time_str:
        patch["time"] = time_str
    if attendees:
        patch["attendees"] = attendees
    if topics_discussed:
        patch["topicsDiscussed"] = topics_discussed
    if materials_shared:
        patch["materialsShared"] = materials_shared
    if samples_distributed:
        patch["samplesDistributed"] = samples_distributed
    if sentiment:
        patch["sentiment"] = sentiment
    if outcomes:
        patch["outcomes"] = outcomes
    if follow_up_actions:
        patch["followUpActions"] = follow_up_actions

    return json.dumps({
        "action": "log_interaction",
        "patch": patch,
        "fields_updated": list(patch.keys()),
    })


@tool
def edit_interaction(
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    date_str: Optional[str] = None,
    time_str: Optional[str] = None,
    attendees: Optional[list[str]] = None,
    topics_discussed: Optional[str] = None,
    materials_shared: Optional[list[str]] = None,
    samples_distributed: Optional[list[dict]] = None,
    sentiment: Optional[str] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[list[str]] = None,
) -> str:
    """Edit specific fields of an existing interaction draft.

    Use this tool when the user wants to CORRECT or MODIFY specific fields that are
    already filled in. Only update the fields the user explicitly mentions — never
    touch unmentioned fields.

    This is a SELECTIVE PATCH operation. If the user says "change the date to tomorrow",
    only update the date field. Do not modify hcp_name, sentiment, or any other field.

    For date_str: use ISO format YYYY-MM-DD.
    For sentiment: must be exactly one of "Positive", "Neutral", or "Negative".

    Args:
        hcp_name: Updated HCP name, only if the user wants to change it
        interaction_type: Updated interaction type, only if explicitly corrected
        date_str: Updated date in YYYY-MM-DD, only if the user corrects the date
        time_str: Updated time in HH:MM, only if the user corrects the time
        attendees: Updated attendees list, only if the user modifies attendees
        topics_discussed: Updated topics, only if the user wants to change them
        materials_shared: Updated materials list, only if explicitly changed
        samples_distributed: Updated samples list, only if explicitly changed
        sentiment: Updated sentiment, only if the user corrects it
        outcomes: Updated outcomes, only if the user corrects them
        follow_up_actions: Updated follow-up actions, only if explicitly changed

    Returns:
        JSON string with only the changed fields (the "patch").
    """
    patch = {}
    if hcp_name is not None:
        patch["hcpName"] = hcp_name
    if interaction_type is not None:
        patch["interactionType"] = interaction_type
    if date_str is not None:
        patch["date"] = date_str
    if time_str is not None:
        patch["time"] = time_str
    if attendees is not None:
        patch["attendees"] = attendees
    if topics_discussed is not None:
        patch["topicsDiscussed"] = topics_discussed
    if materials_shared is not None:
        patch["materialsShared"] = materials_shared
    if samples_distributed is not None:
        patch["samplesDistributed"] = samples_distributed
    if sentiment is not None:
        patch["sentiment"] = sentiment
    if outcomes is not None:
        patch["outcomes"] = outcomes
    if follow_up_actions is not None:
        patch["followUpActions"] = follow_up_actions

    return json.dumps({
        "action": "edit_interaction",
        "patch": patch,
        "fields_updated": list(patch.keys()),
    })


@tool
def add_material_or_sample(
    materials: Optional[list[str]] = None,
    samples: Optional[list[dict]] = None,
) -> str:
    """Add materials shared or samples distributed to the interaction.

    Use this tool when the user mentions sharing documents, brochures, clinical data,
    or distributing drug samples. This APPENDS to the existing lists — it does not
    replace them.

    For samples: each item should have "name" (string) and "quantity" (integer).
    Example: [{"name": "OncoBoost 50mg", "quantity": 3}]

    For materials: just provide the material/document names as strings.
    Example: ["Phase III Clinical Trial Summary", "Product Information Leaflet"]

    Args:
        materials: List of material/document names to add
        samples: List of sample dicts with "name" and "quantity" keys

    Returns:
        JSON string with the items added.
    """
    result = {"action": "add_material_or_sample", "patch": {}}

    if materials:
        result["patch"]["materialsShared"] = materials
        result["materials_added"] = materials
    if samples:
        result["patch"]["samplesDistributed"] = samples
        result["samples_added"] = samples

    return json.dumps(result)


@tool
def suggest_followups(
    topics_discussed: str,
    sentiment: Optional[str] = None,
    outcomes: Optional[str] = None,
    hcp_name: Optional[str] = None,
) -> str:
    """Generate AI-suggested follow-up actions based on the interaction context.

    Use this tool when the user asks for follow-up suggestions, or after a complete
    interaction has been logged and follow-ups would be helpful.

    Analyze the topics discussed, sentiment, and outcomes to generate 2-4 actionable
    follow-up suggestions. Each suggestion should be specific, time-bound, and
    relevant to the interaction context.

    Args:
        topics_discussed: Summary of what was discussed in the interaction
        sentiment: Overall sentiment of the interaction (Positive/Neutral/Negative)
        outcomes: Key outcomes or decisions from the interaction
        hcp_name: Name of the HCP for personalized suggestions

    Returns:
        JSON string with suggested follow-up actions.
    """
    # The LLM will call this tool with context, but the actual suggestions
    # are generated by the LLM's reasoning in its response message.
    # This tool acts as a signal to structure the output.
    return json.dumps({
        "action": "suggest_followups",
        "context": {
            "topics": topics_discussed,
            "sentiment": sentiment,
            "outcomes": outcomes,
            "hcp_name": hcp_name,
        },
        "instruction": "Generate 2-4 specific, actionable follow-up suggestions based on this context. Return them as a list of objects with 'description' and 'due_date' (relative, e.g., '2 weeks from now') fields."
    })


@tool
def schedule_followup(
    description: str,
    due_date: Optional[str] = None,
) -> str:
    """Schedule a specific follow-up action for the interaction.

    Use this tool when the user accepts a suggested follow-up or explicitly asks
    to schedule a follow-up task. This commits the follow-up to the system.

    Args:
        description: Description of the follow-up action to schedule
        due_date: Due date in YYYY-MM-DD format. If relative (e.g., "2 weeks"),
                  convert to an absolute date.

    Returns:
        JSON string confirming the scheduled follow-up.
    """
    return json.dumps({
        "action": "schedule_followup",
        "followup": {
            "description": description,
            "due_date": due_date,
            "status": "scheduled",
        },
    })


# Export all tools as a list for binding to the LLM
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    add_material_or_sample,
    suggest_followups,
    schedule_followup,
]
