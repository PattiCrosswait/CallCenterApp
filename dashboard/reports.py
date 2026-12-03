"""The single manager-facing sample report retained for each category."""

REPORTS = [
    {
        "category": "Call volume & demand",
        "title": "Calls by day, hour & channel",
        "key": "calls",
        "description": "Conversation rhythm across the selected period.",
    },
    {
        "category": "Service-level performance",
        "title": "Calls answered within 30 seconds",
        "key": "sla",
        "description": "Service-level attainment against the 80% target.",
    },
    {
        "category": "Staff & workforce",
        "title": "Availability, occupancy & adherence",
        "key": "occupancy",
        "description": "A balanced view of schedule and workload health.",
    },
    {
        "category": "Member experience",
        "title": "Member satisfaction scores",
        "key": "satisfaction",
        "description": "Survey results from members after a conversation.",
    },
    {
        "category": "Financial & sales opportunities",
        "title": "Product referrals & conversions",
        "key": "referrals",
        "description": "Loan, card, deposit and insurance conversations.",
    },
    {
        "category": "Risk, fraud & compliance",
        "title": "Quality-assurance review results",
        "key": "quality",
        "description": "Reviewed calls measured against the QA target.",
    },
    {
        "category": "Operational trends",
        "title": "Targets vs. prior period",
        "key": "resolution",
        "description": "Current outcomes alongside the previous period.",
    },
]
