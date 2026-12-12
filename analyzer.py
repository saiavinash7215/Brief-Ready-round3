"""Transparent, rule-based project-request analyzer for the BriefReady MVP.

It deliberately avoids presenting guesses as client-confirmed requirements.
The rules are a practical baseline and should be reviewed by a human.
"""
import re

VAGUE_TERMS = {
    'modern': 'What visual style, examples, or design references should define “modern”?',
    'simple': 'What should be included in the simplest acceptable version?',
    'quickly': 'What exact target date or delivery milestone do you have in mind?',
    'asap': 'What is the exact deadline, and is there a priority trade-off?',
    'user-friendly': 'Which users will use this, and what tasks should be easy for them?',
    'best': 'What measurable criteria define “best” for this project?',
    'secure': 'Which security, privacy, or compliance requirements must be met?',
    'cheap': 'What budget range should the solution stay within?',
    'professional': 'Are there brand guidelines or examples that define the expected look?',
    'fast': 'What response time or performance target is expected?',
}

FEATURE_PATTERNS = [
    ('authentication', r'\b(login|log in|sign in|authentication|register|signup|sign up)\b'),
    ('payment', r'\b(payment|payments|checkout|stripe|paypal|razorpay|gateway)\b'),
    ('shopping / e-commerce', r'\b(shop|shopping|e-?commerce|products|cart|store)\b'),
    ('dashboard', r'\b(dashboard|admin panel|analytics panel)\b'),
    ('booking', r'\b(booking|appointment|reservation|schedule)\b'),
    ('search', r'\b(search|filter|sorting)\b'),
    ('notifications', r'\b(notification|notifications|alerts|email updates)\b'),
    ('mobile application', r'\b(mobile app|android app|ios app)\b'),
    ('website', r'\b(website|web site|web app|web application|webpage|web page)\b'),
    ('API', r'\b(api|integration|integrate)\b'),
    ('reports', r'\b(report|reports|reporting|export)\b'),
]

PAGE_TERMS = ['home page', 'homepage', 'about page', 'contact page', 'product page', 'pricing page', 'checkout page', 'login page', 'profile page']


def _sentences(text):
    parts = re.split(r'(?<=[.!?])\s+|\n+', text)
    return [p.strip(' -•\t') for p in parts if p.strip(' -•\t')]


def _has_any(text, terms):
    low = text.lower()
    return any(t in low for t in terms)


def analyze_request(message):
    original = message.strip()
    low = original.lower()
    sentences = _sentences(original)
    confirmed = []
    unclear = []
    missing = []
    questions = []
    seen = set()

    # Extract explicit feature mentions and retain a source phrase.
    for label, pattern in FEATURE_PATTERNS:
        match = re.search(pattern, original, re.I)
        if match:
            phrase = next((s for s in sentences if re.search(pattern, s, re.I)), match.group(0))
            key = label.lower()
            if key not in seen:
                confirmed.append({'item': label.capitalize() + ' is requested', 'evidence': phrase, 'status': 'Confirmed'})
                seen.add(key)

    # Extract dates / deadlines only when explicit date-like wording exists.
    date_match = re.search(r'\b(by|before|on|deadline|due)\b[^.!?\n]{0,55}', original, re.I)
    if date_match:
        phrase = date_match.group(0).strip()
        confirmed.append({'item': 'A deadline or date is mentioned', 'evidence': phrase, 'status': 'Confirmed'})
    elif _has_any(low, ['quickly', 'asap', 'urgent', 'soon', 'fast']) or not date_match:
        missing.append({'item': 'Exact deadline', 'reason': 'No specific calendar date or delivery milestone was found.'})
        questions.append({'priority': 'High', 'question': 'What is the exact target completion date and are there intermediate milestones?'})

    # Vague terms are unclear, not confirmed requirements.
    for term, question in VAGUE_TERMS.items():
        m = re.search(r'\b' + re.escape(term) + r'\b', low)
        if m:
            phrase = next((s for s in sentences if re.search(r'\b' + re.escape(term) + r'\b', s, re.I)), term)
            unclear.append({'item': f'“{term}” needs clarification', 'evidence': phrase, 'status': 'Unclear'})
            questions.append({'priority': 'High' if term in ['asap', 'quickly', 'secure'] else 'Medium', 'question': question})

    # Identify scope areas that were not specified. Do not infer them.
    if not _has_any(low, PAGE_TERMS):
        missing.append({'item': 'Required pages or screens', 'reason': 'No specific page or screen list was found.'})
        questions.append({'priority': 'High', 'question': 'Which pages or screens must the first version include?'})
    if not _has_any(low, ['content', 'copy', 'text', 'images', 'photos', 'provided by', 'provide the content']):
        missing.append({'item': 'Content and asset responsibility', 'reason': 'The request does not say who supplies text, images, or other content.'})
        questions.append({'priority': 'Medium', 'question': 'Who will provide the text, images, product data, and other content?'})
    if not _has_any(low, ['budget', 'cost', 'price', '₹', '$', 'usd', 'inr']):
        missing.append({'item': 'Budget or cost range', 'reason': 'No budget or cost range was found.'})
        questions.append({'priority': 'Medium', 'question': 'Is there an agreed budget or cost range for this project?'})
    if not _has_any(low, ['owner', 'responsible', 'team will', 'client will', 'we will', 'you will', 'provided by']):
        missing.append({'item': 'Responsibilities', 'reason': 'Ownership of content, approvals, and project tasks is not specified.'})
        questions.append({'priority': 'Medium', 'question': 'Who is responsible for content, feedback, approvals, and final acceptance?'})

    # Avoid duplicate questions while preserving order.
    q_seen = set()
    unique_questions = []
    for q in questions:
        if q['question'] not in q_seen:
            unique_questions.append(q)
            q_seen.add(q['question'])
    if not confirmed:
        unclear.append({'item': 'The request needs a human review before scope can be confirmed', 'evidence': original[:220], 'status': 'Unclear'})

    deliverables = []
    for item in confirmed:
        deliverables.append({'task': 'Confirm and detail: ' + item['item'], 'done': False, 'source': item['evidence']})
    for item in missing:
        deliverables.append({'task': 'Resolve: ' + item['item'], 'done': False, 'source': 'To be confirmed'})
    if not deliverables:
        deliverables.append({'task': 'Review the request with the client and agree on the first deliverable', 'done': False, 'source': 'To be confirmed'})

    brief_lines = [
        'PROJECT BRIEF – DRAFT',
        '',
        'Original request:', original,
        '',
        'Confirmed requirements:',
    ]
    brief_lines += [f"- {x['item']} (Source: {x['evidence']})" for x in confirmed] or ['- None can be safely confirmed from the supplied request.']
    brief_lines += ['', 'Unclear items:']
    brief_lines += [f"- {x['item']} (Source: {x['evidence']})" for x in unclear] or ['- None detected by the current rules.']
    brief_lines += ['', 'Missing decisions:']
    brief_lines += [f"- {x['item']} – To be confirmed" for x in missing] or ['- No obvious missing fields detected; review with the client.']
    brief_lines += ['', 'Scope note: This is a draft for human review. Do not treat assumptions or unanswered items as approved requirements.']

    return {
        'original_request': original,
        'confirmed': confirmed,
        'unclear': unclear,
        'missing': missing,
        'questions': unique_questions,
        'deliverables': deliverables,
        'brief': '\n'.join(brief_lines),
        'summary': {
            'confirmed_count': len(confirmed),
            'unclear_count': len(unclear),
            'missing_count': len(missing),
            'question_count': len(unique_questions),
        },
        'notice': 'Automated first-pass analysis. Review every item with the client before treating it as agreed scope.'
    }
